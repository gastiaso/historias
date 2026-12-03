"""Serie larga de la historia «Jóvenes» (2006-2026): los barómetros de 2006 a 2020 unidos a los de la edición.

Uso:
    python datos/preparar_jovenes_larga.py RUTA/barometros_armonizados_v2026-10.parquet RUTA/ANTIGUOS

ANTIGUOS es una de estas dos cosas:
- la raíz de una copia de barometros con la ampliación hacia atrás (rama ampliacion-2006): se leen los .sav de
  datos/extract/ con la variable que da inventario/crosswalk_revisado.csv para cada estudio;
- un parquet armonizado que ya traiga los barómetros anteriores a 2021 (cuando la ampliación esté publicada).

Escribe static/datos/jovenes/larga.json: las series por periodos y las cifras que puede citar el guion (con el
mismo formato que texto.json; sus nombres empiezan por «l_»).

Periodos: años naturales, salvo en el cambio de modo, para que ningún periodo mezcle entrevistas en persona y por
teléfono:
- «2019» va de enero de 2019 a marzo de 2020 (en persona: en papel y, desde noviembre de 2019, con tableta);
- «2020» va de abril a diciembre de 2020 (por teléfono, como desde entonces).
2006 empieza en marzo (la pregunta de problemas, como hoy) y 2026 acaba en el último barómetro de la edición.

Ponderación: desde 2021, la homogénea con nivel de estudios (peso_estudios), como el resto de la historia; antes,
la del CIS (casi todos los barómetros son autoponderados: muestra por cuotas de sexo y edad). Mismas medidas y
márgenes que preparar_jovenes.py, de donde se toman las funciones.
Requiere pandas, pyarrow y, para leer los .sav, pyreadstat."""
import argparse, hashlib, json, math, os, sys
from pathlib import Path
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from preparar_jovenes import Cifras, media, pct, dif, MINIMO  # noqa: E402

CAMBIO_MODO = '2020-04'          # primer barómetro por teléfono
TABLETA = '2019-11'              # primer barómetro con tableta
COHORTE = (1991, 1996)           # la generación que tenía 18-24 años hacia 2014-2018 (está en el paso «generaciones»)


def huella(ruta):
    h = hashlib.sha256()
    with open(ruta, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def antiguos_desde_rama(raiz):
    """2006-2020 desde los .sav extraídos de la rama de la ampliación, con la variable del crosswalk revisado."""
    import pyreadstat
    cw = pd.read_csv(raiz / 'inventario' / 'crosswalk_revisado.csv', dtype=str)
    cw = cw[(cw.mes < '2021-01') & cw.concepto.isin(['sexo', 'edad', 'ideologia', 'religiosidad', 'peso'])]
    filas = []
    for est, g in cw.groupby('estudio'):
        v = {r.concepto: r.variable for r in g.itertuples() if isinstance(r.variable, str) and r.nivel_final != 'AUSENTE'}
        d, meta = pyreadstat.read_sav(str(raiz / 'datos' / 'extract' / est / f'{est}.sav'), usecols=list(dict.fromkeys(v.values())))
        lab = meta.variable_value_labels
        sx = d[v['sexo']].map(lab.get(v['sexo'], {}))
        out = pd.DataFrame({'mes': g.mes.iloc[0], 'estudio': est}, index=d.index)
        out['sexo'] = np.where(sx.str.startswith('Hombre'), 'Hombre', np.where(sx.str.startswith('Mujer'), 'Mujer', None))
        e = pd.to_numeric(d[v['edad']], errors='coerce')
        out['edad'] = e.where((e >= 18) & (e < 99))
        if 'ideologia' in v:   # 1-10; 98 (N.S.) y 99 (N.C.) quedan fuera, como en la herramienta
            i = pd.to_numeric(d[v['ideologia']], errors='coerce')
            out['ideologia'] = i.where((i >= 1) & (i <= 10))
            out['con_ideologia'] = True
        else:                  # septiembre de 2013 (2997) no la pregunta
            out['ideologia'] = np.nan
            out['con_ideologia'] = False
        out['religiosidad'] = d[v['religiosidad']].map(lab.get(v['religiosidad'], {}))
        out['peso'] = pd.to_numeric(d[v['peso']], errors='coerce') if 'peso' in v else 1.0
        assert out.sexo.isna().mean() < 0.001, (est, 'sexo sin rótulo')   # 3247 y 3261 traen un N.C. cada uno
        filas.append(out)
    return pd.concat(filas, ignore_index=True), {'crosswalk_sha256': huella(raiz / 'inventario' / 'crosswalk_revisado.csv')}


def antiguos_desde_parquet(ruta):
    d = pd.read_parquet(ruta, columns=['mes', 'estudio', 'sexo', 'edad', 'ideologia', 'religiosidad', 'peso'])
    d = d[d.mes < '2021-01'].copy()
    for c in ('sexo', 'religiosidad', 'estudio'):
        d[c] = d[c].astype(str)
    sin = d.groupby('estudio').ideologia.transform(lambda s: s.notna().any())
    d['con_ideologia'] = sin
    return d, {'parquet_sha256': huella(ruta)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('parquet')
    ap.add_argument('antiguos')
    ap.add_argument('--salida', default=os.path.join(os.path.dirname(__file__), '..', 'static', 'datos', 'jovenes'))
    a_ = ap.parse_args()

    ant = Path(a_.antiguos)
    a, origen = antiguos_desde_parquet(ant) if ant.suffix == '.parquet' else antiguos_desde_rama(ant)
    a['w'] = a.peso
    n = pd.read_parquet(a_.parquet, columns=['mes', 'estudio', 'sexo', 'edad', 'ideologia', 'religiosidad', 'peso', 'peso_estudios'])
    for c in ('sexo', 'religiosidad', 'estudio'):
        n[c] = n[c].astype(str)
    n['w'] = n.peso_estudios
    n['con_ideologia'] = True
    assert n.mes.min() == '2021-01' and a.mes.max() < '2021-01'
    d = pd.concat([a, n], ignore_index=True)
    assert d.w.notna().all() and (d.w > 0).all()

    d['anio'] = d.mes.str[:4]
    d['per'] = d.anio
    d.loc[(d.mes >= '2019-01') & (d.mes < CAMBIO_MODO), 'per'] = '2019'
    d.loc[(d.mes >= CAMBIO_MODO) & (d.mes < '2021-01'), 'per'] = '2020'
    d['telefono'] = d.mes >= CAMBIO_MODO
    d['cat'] = d.religiosidad.str.startswith('Católic')
    d['eg'] = np.where(d.edad < 25, '18-24', np.where(d.edad >= 65, '65 y más', 'otra'))
    d['nac'] = d.anio.astype(int) - d.edad

    periodos = sorted(d.per.unique())
    jov = d[d.eg == '18-24']
    ideo = d[d.con_ideologia]          # para las medias, fuera el barómetro sin la pregunta
    ji = ideo[ideo.eg == '18-24']

    def M(x):
        r = media(x, 'ideologia', 'w')
        assert r['n'] >= MINIMO, ('menos de 50 entrevistas', r['n'])
        return r

    def dato(r):
        return {'v': round(r['v'], 3), 'lo': round(r['lo'], 3), 'hi': round(r['hi'], 3), 'n': r['n']}

    def dato_pct(r):
        return {'v': round(r['v'], 1), 'lo': round(r['lo'], 1), 'hi': round(r['hi'], 1), 'n': r['n']}

    S = {k: [] for k in ('h', 'm', 'h65', 'brecha', 'nietos', 'cat_h', 'cat_m', 'todos')}
    meta = []
    for p in periodos:
        g, gi = d[d.per == p], ideo[ideo.per == p]
        j, jj = jov[jov.per == p], ji[ji.per == p]
        meses = sorted(g.mes.unique())
        meta.append({'p': p, 'desde': meses[0], 'hasta': meses[-1], 'barometros': len(meses),
                     'tableta': bool(((g.mes >= TABLETA) & (g.mes < CAMBIO_MODO)).any()), 'telefono': bool(g.telefono.all())})
        assert g.telefono.all() or not g.telefono.any(), ('periodo con los dos modos', p)
        h, m = M(jj[jj.sexo == 'Hombre']), M(jj[jj.sexo == 'Mujer'])
        h65 = M(gi[(gi.eg == '65 y más') & (gi.sexo == 'Hombre')])
        S['h'].append(dato(h)); S['m'].append(dato(m)); S['h65'].append(dato(h65))
        b, pm = dif(h, m); S['brecha'].append({'v': round(b, 3), 'lo': round(b - pm, 3), 'hi': round(b + pm, 3)})
        b, pm = dif(h, h65); S['nietos'].append({'v': round(b, 3), 'lo': round(b - pm, 3), 'hi': round(b + pm, 3)})
        for s, sx in (('cat_h', 'Hombre'), ('cat_m', 'Mujer')):
            x = j[j.sexo == sx]
            S[s].append(dato_pct(pct(x, x.cat, 'w')))
        S['todos'].append(dato(M(gi)))

    # ---- Cifras que puede citar el guion
    C = Cifras()
    ix = {p: k for k, p in enumerate(periodos)}
    antes = [p for p in periodos if p <= '2018']           # 2006-2018, en persona y sin la tableta
    hasta20 = [p for p in periodos if p <= '2020']

    def media_de(x, que, nombre):
        C.media(nombre, M(x), que)

    def brecha(x, nombre, que):
        h, m = M(x[x.sexo == 'Hombre']), M(x[x.sexo == 'Mujer'])
        b, pm = dif(h, m)
        C.puntos(nombre, b, que, 2, pm=pm)
        return b

    C.texto('l_desde', f"{['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'][int(meta[0]['desde'][5:]) - 1]} de {meta[0]['desde'][:4]}", 'Primer barómetro de la serie larga')
    C.texto('l_barometros_antes', str(int(d[d.mes < '2021-01'].mes.nunique())), 'Barómetros de 2006 a 2020')
    C.texto('l_entrevistas_antes', f"{int((jov.mes < '2021-01').sum()):,}".replace(',', '.'), 'Entrevistas a personas de 18 a 24 años, de 2006 a 2020')
    x = ji[ji.per.isin(antes)]
    brecha(x, 'l_brecha_06_18', 'Distancia hombres − mujeres de 18-24, 2006-2018 agrupado (en persona)')
    maxb = max(S['brecha'][ix[p]]['v'] for p in antes)
    C.puntos('l_brecha_max_06_18', maxb, 'Distancia hombres − mujeres de 18-24: la mayor de un año, 2006-2018', 2)
    for p in ('2019', '2020'):
        b = S['brecha'][ix[p]]
        C.puntos(f'l_brecha_{p}', b['v'], f'Distancia hombres − mujeres de 18-24, periodo «{p}» de la serie larga', 2, pm=b['hi'] - b['v'])
    brecha(ideo[ideo.per == '2019'], 'l_brecha_todas_2019', 'Distancia hombres − mujeres, todas las edades, ene-2019 a mar-2020 (en persona)')
    brecha(ideo[ideo.per == '2020'], 'l_brecha_todas_2020', 'Distancia hombres − mujeres, todas las edades, abr-dic 2020 (teléfono)')
    hmax = max(hasta20, key=lambda p: S['h'][ix[p]]['v'])
    C.media('l_ideo_h_max_06_20', S['h'][ix[hmax]], f'La media más alta de los hombres de 18-24 de 2006 a 2020 (año {hmax})')
    C.texto('l_ideo_h_max_anio', hmax, 'Año de esa media más alta')
    for f_, nombre in ((min, 'min'), (max, 'max')):
        p = f_(hasta20, key=lambda p: S['m'][ix[p]]['v'])
        C.media(f'l_ideo_m_{nombre}_06_20', S['m'][ix[p]], f'La media {"más baja" if nombre == "min" else "más alta"} de las mujeres de 18-24 de 2006 a 2020 (año {p})')
    for p in ('2023', '2024', '2025', '2026'):
        C.media(f'l_ideo_h_{p}', S['h'][ix[p]], f'Autoubicación media de hombres de 18-24, año {p}')
    sin = lambda x: pct(x, x.ideologia.isna(), 'w')
    C.pct('l_sin_persona', sin(jov[(jov.mes < CAMBIO_MODO) & jov.estudio.ne('2997')]), 'No se sitúa en la escala, 18-24, en persona (2006 a marzo de 2020)')
    C.pct('l_sin_telefono', sin(jov[jov.telefono]), 'No se sitúa en la escala, 18-24, por teléfono (abril de 2020 a 2026)')

    # Nietos y abuelos (hombres) y nietas y abuelas
    na = [S['nietos'][ix[p]]['v'] for p in hasta20]
    C.puntos('l_nietos_min_06_20', min(abs(v) for v in na), 'Hombres de 18-24 menos hombres de 65 y más: la menor distancia de un año, 2006-2020 (todos negativos)', 2)
    C.puntos('l_nietos_max_06_20', max(abs(v) for v in na), 'Lo mismo: la mayor', 2)
    assert all(v < 0 for v in na)
    for p in ('2021', '2022', '2023', '2026'):
        b = S['nietos'][ix[p]]
        C.puntos(f'l_nietos_{p}', b['v'], f'Hombres de 18-24 menos hombres de 65 y más, {p}', 2, signo=True, pm=b['hi'] - b['v'])
    ult = sorted(n.mes.unique())[-11:]
    for nombre, x, que in (('l_nietas_06_20', ideo[ideo.mes < '2021-01'], '2006-2020 agrupado'), ('l_nietas_ult', ideo[ideo.mes.isin(ult)], 'último año')):
        mj, mv = M(x[(x.eg == '18-24') & (x.sexo == 'Mujer')]), M(x[(x.eg == '65 y más') & (x.sexo == 'Mujer')])
        b, pm = dif(mj, mv)
        assert b < 0
        C.puntos(nombre, b, f'Mujeres de 18-24 menos mujeres de 65 y más, {que} (en valor absoluto: ellas, a la izquierda)', 2, pm=pm)

    # Generación de 1991-1996: cuando tenía 18-27 años (2014-2018, en persona) y en el último año
    c0, c1 = COHORTE
    coh = ideo[(ideo.nac >= c0) & (ideo.nac <= c1)]
    x = coh[coh.anio.between('2014', '2018')]
    brecha(x, 'l_brecha_coh_1991_1996_14_18', f'Distancia hombres − mujeres entre los nacidos en {c0}-{c1}, 2014-2018 (en persona)')
    C.texto('l_edad_coh_1991_1996_14_18', f'{int(x.edad.min())} y {int(x.edad.max())}', 'Edades de esa generación en 2014-2018 (año de la entrevista menos año de nacimiento)')

    # Religión
    C.texto('l_cat_anios_mas_ellas', f"{periodos[0]} a {max(p for p in periodos if S['cat_m'][ix[p]]['v'] > S['cat_h'][ix[p]]['v'])}",
            'Años en que había más católicas que católicos entre los de 18 a 24')
    assert all(S['cat_m'][ix[p]]['v'] > S['cat_h'][ix[p]]['v'] for p in periodos if p <= '2023')
    assert all(S['cat_h'][ix[p]]['v'] > S['cat_m'][ix[p]]['v'] for p in periodos if p >= '2024')
    for p in (periodos[0], '2019', '2021'):
        for s, nom in (('h', 'hombres'), ('m', 'mujeres')):
            C.pct(f'l_cat_{s}_{p}', S[f'cat_{s}'][ix[p]], f'Se declara católico (practicante o no), {nom} de 18-24, periodo «{p}»')
    for s, nom in (('h', 'hombres'), ('m', 'mujeres')):
        C.pct(f'l_cat_{s}_2020', S[f'cat_{s}'][ix['2020']], f'Se declara católico, {nom} de 18-24, abril-diciembre de 2020 (teléfono)')

    larga = {
        'edicion': {'desde': meta[0]['desde'], 'hasta': meta[-1]['hasta'], 'cambio_modo': CAMBIO_MODO, 'tableta': TABLETA},
        'fuentes': {'edicion_parquet_sha256': huella(a_.parquet), **origen, 'estudios_antes': int(a.estudio.nunique())},
        'periodos': meta,
        'jovenes': {'h': S['h'], 'm': S['m'], 'brecha': S['brecha']},
        'mayores_h': S['h65'], 'nietos_abuelos': S['nietos'],
        'catolicos': {'h': S['cat_h'], 'm': S['cat_m']},
        'todos': S['todos'],
        'texto': C.c,
    }

    def limpio(o):
        return o.item() if hasattr(o, 'item') else str(o)
    with open(os.path.join(a_.salida, 'larga.json'), 'w', encoding='utf-8') as f:
        json.dump(larga, f, ensure_ascii=False, separators=(',', ':'), default=limpio)
    print('ok:', len(periodos), 'periodos,', len(d), 'entrevistas,', int(len(jov)), 'de 18-24,', len(C.c), 'cifras')
    for k, p in enumerate(periodos):
        print(f"  {p} {meta[k]['desde']}..{meta[k]['hasta']} ({meta[k]['barometros']}) h {S['h'][k]['v']:.2f} m {S['m'][k]['v']:.2f} "
              f"dist {S['brecha'][k]['v']:+.2f} nietos {S['nietos'][k]['v']:+.2f} cat {S['cat_h'][k]['v']:.1f}/{S['cat_m'][k]['v']:.1f}")


if __name__ == '__main__':
    main()
