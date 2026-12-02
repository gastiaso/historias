"""Datos de la historia «Jóvenes» a partir de los microdatos armonizados de Barómetro a barómetro.

Uso:
    python datos/preparar_jovenes.py RUTA/barometros_armonizados_v2026-10.parquet RUTA/MD3411.zip RUTA/MD3584.zip

Los dos ZIP son los microdatos de las encuestas preelectorales del CIS de las generales de 2023 (estudio 3411) y de
2026 (estudio 3584), tal como los publica el CIS. Sirven de contraste: muestras mucho mayores, en un solo momento,
que no entran en las series.

Escribe en static/datos/jovenes/: serie.json, grupos.json, puntos.json y texto.json.
Medida principal: autoubicación media en la escala ideológica (1, izquierda; 10, derecha), solo entre quienes se
sitúan en ella, de hombres y mujeres de 18 a 24 años, por semestres (S1: enero-junio; S2: julio-diciembre). Además,
el reparto en izquierda (1-4), centro (5-6) y derecha (7-10), la distancia entre sexos por edad y por año de
nacimiento, y el porcentaje que se declara católico.
Ponderación homogénea con nivel de estudios (peso_estudios) en toda la serie, para poder comparar los años de antes
y de después de noviembre de 2023. Márgenes al 95 %: intervalo de Wilson sobre el tamaño efectivo (efecto de diseño
de Kish) en los porcentajes; normal con el tamaño efectivo en las medias; suma de varianzas en las diferencias.
«Último año»: los 11 barómetros más recientes. Ningún dato de los gráficos con menos de 50 entrevistas.
La nube es una muestra de entrevistas de 18 a 24 años elegida con probabilidad proporcional a esa ponderación,
con semilla fija.
Requiere pandas y pyarrow."""
import argparse, hashlib, io, json, math, os, zipfile
import numpy as np, pandas as pd


RUTA = None  # la pone main() con el argumento
EDICION = 'v2026-10'
T5 = ['Izquierda (1-2)', 'Centro izquierda (3-4)', 'Centro (5-6)', 'Centro derecha (7-8)', 'Derecha (9-10)']
BL = ['izq', 'centro', 'der']
BL_NOMBRE = {'izq': 'Izquierda (1-4)', 'centro': 'Centro (5-6)', 'der': 'Derecha (7-10)', 'sin': 'No se sitúa'}
MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
W = 'peso_estudios'
EG = ['18-24', '25-34', '35-44', '45-64', '65 y más']
SX = [('Hombre', 'h', 'hombres'), ('Mujer', 'm', 'mujeres')]
CAT = ['Católico/a practicante', 'Católico/a no practicante']
COHORTES = [('1986-1990', 1986, 1990), ('1991-1996', 1991, 1996), ('1997-2002', 1997, 2002), ('2003-2008', 2003, 2008)]
PUNTOS_POR_MES = 120
SEMILLA = 11
MINIMO = 50
# Encuestas preelectorales del CIS (fechas de campo y tamaño, de su ficha técnica). Su peso (PESO) ajusta por
# estudios en 2026, pero no en 2023, cuando el CIS aún no lo hacía.
PREELECTORALES = {
    '3411': {'clave': 'pre23', 'nombre': 'Preelectoral de las elecciones generales de 2023', 'desde': '2023-06-08',
             'hasta': '2023-06-27', 'entrevistas': 29201, 'edad': 'EDAD'},
    '3584': {'clave': 'pre26', 'nombre': 'Preelectoral de las elecciones generales de 2026', 'desde': '2026-10-07',
             'hasta': '2026-10-30', 'entrevistas': 45074, 'edad': 'EDADEXACTA'},
}


def cargar(cols):
    base = ['mes', 'estudio', 'peso', 'peso_estudios', 'ideologia', 'ideologia_g', 'edad', 'sexo']
    d = pd.read_parquet(RUTA, columns=list(dict.fromkeys(base + list(cols))))
    d['anio'] = d.mes.str[:4]
    d['sem'] = d.anio + np.where(d.mes.str[5:].astype(int) <= 6, '-S1', '-S2')
    ig = d.ideologia_g.astype(str)
    d['bl'] = np.where(ig.isin(T5[:2]), 'izq', np.where(ig.eq(T5[2]), 'centro', np.where(ig.isin(T5[3:]), 'der', 'sin')))
    d['eg'] = np.where(d.edad < 25, '18-24', np.where(d.edad < 35, '25-34', np.where(d.edad < 45, '35-44',
                       np.where(d.edad < 65, '45-64', '65 y más'))))
    d['uno'] = 1.0
    return d


def ultimos(d, k=11):
    """Meses del «último año»: los k barómetros más recientes (no hay barómetro en agosto)."""
    return sorted(d.mes.unique())[-k:]


def mes_largo(m):
    return f"{MESES[int(m[5:]) - 1]} de {m[:4]}"


def wilson(p, n):
    z = 1.96
    if n <= 0:
        return (None, None)
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, c - h), min(1.0, c + h))


def pct(df, mask, w=W):
    """% ponderado de mask sobre df (todas las filas de df son la base)."""
    n = len(df)
    if n == 0:
        return {'v': None, 'lo': None, 'hi': None, 'n': 0, 'nef': 0}
    ww = df[w].to_numpy(float)
    y = np.asarray(mask, bool)
    p = float((ww * y).sum() / ww.sum())
    nef = float(ww.sum()) ** 2 / float((ww * ww).sum())
    lo, hi = wilson(p, nef)
    return {'v': 100 * p, 'lo': 100 * lo, 'hi': 100 * hi, 'n': n, 'nef': nef}


def media(df, col, w=W):
    """Media ponderada de col entre quien tiene dato, con margen normal sobre el tamaño efectivo."""
    x = df[col].to_numpy(float)
    ww = df[w].to_numpy(float)
    ok = ~np.isnan(x)
    x, ww = x[ok], ww[ok]
    if len(x) == 0:
        return {'v': None, 'lo': None, 'hi': None, 'n': 0, 'nef': 0, 'et': None}
    mu = float((x * ww).sum() / ww.sum())
    nef = float(ww.sum()) ** 2 / float((ww * ww).sum())
    et = math.sqrt(float((ww * (x - mu) ** 2).sum() / ww.sum()) / nef)
    return {'v': mu, 'lo': mu - 1.96 * et, 'hi': mu + 1.96 * et, 'n': int(len(x)), 'nef': nef, 'et': et}


def dif(a, b):
    """Diferencia de dos medias independientes y su margen al 95 %."""
    return a['v'] - b['v'], 1.96 * math.hypot(a['et'], b['et'])


def es(x, dec=1):
    return '–' if x is None or (isinstance(x, float) and math.isnan(x)) else f'{x:.{dec}f}'.replace('.', ',')


def miles(n):
    return f'{int(round(n)):,}'.replace(',', '.')


def clave(g):
    return g.replace(' y más', '_mas').replace('-', '_')


class Cifras:
    """Registro de las cifras que puede citar el guion: tipo ('pct' o None), v, lo, hi, n y, para las que no son
    porcentajes, texto ya escrito (las medias y distancias de la escala, con dos decimales). Lo lee
    src/lib/jovenes/cifras.js. Campos que solo usa el sitio:
      escala: es una media o una distancia en la escala 1-10; uno: su texto con un decimal, que es como la escribe
      el sitio (texto lleva dos);
      pm: margen (±) de una distancia; ic: intervalo [lo, hi] de una cifra escrita; nm: entrevistas de esa cifra."""

    def __init__(self):
        self.c = {}

    def _pon(self, nombre, d):
        if nombre in self.c:
            raise ValueError(f'cifra repetida: {nombre}')
        self.c[nombre] = d

    def pct(self, nombre, r, que, tipo='pct'):
        self._pon(nombre, {'tipo': tipo, 'v': round(r['v'], 1), 'lo': round(r['lo'], 1), 'hi': round(r['hi'], 1),
                           'n': r['n'], 'que': que})

    def media(self, nombre, r, que, dec=2):
        self._pon(nombre, {'tipo': None, 'texto': es(r['v'], dec), 'v': round(r['v'], 3), 'lo': round(r['lo'], 3),
                           'hi': round(r['hi'], 3), 'n': r['n'], 'que': que, 'escala': True, 'uno': es(r['v'], 1)})

    def texto(self, nombre, texto, que, v=None, escala=False, ic=None, nm=None):
        d = {'tipo': None, 'texto': str(texto), 'v': v, 'lo': None, 'hi': None, 'n': None, 'que': que}
        if escala:
            d['escala'] = True
            d['uno'] = es(v, 1)
        if ic is not None:
            d['ic'] = [round(float(ic[0]), 3), round(float(ic[1]), 3)]
        if nm is not None:
            d['nm'] = int(nm)
        self._pon(nombre, d)

    def puntos(self, nombre, valor, que, dec=1, signo=False, pm=None):
        nulo = round(valor, dec) == 0
        t = es(abs(valor) if (not signo or nulo) else valor, dec)
        if signo and valor > 0 and not nulo:
            t = '+' + t
        d = {'tipo': None, 'texto': t, 'v': round(valor, 3), 'lo': None, 'hi': None, 'n': None, 'que': que}
        if dec == 2:  # las diferencias con dos decimales son todas de la escala 1-10
            d['escala'] = True
            nulo1 = round(valor, 1) == 0
            d['uno'] = es(abs(valor) if (not signo or nulo1) else valor, 1)
            if signo and valor > 0 and not nulo1:
                d['uno'] = '+' + d['uno']
        if pm is not None:
            d['pm'] = round(float(pm), 3)
        self._pon(nombre, d)


def pps_sistematico(w, k, rng):
    """k índices elegidos con probabilidad proporcional al peso w, sin repetir (muestreo sistemático en orden al
    azar). Una entrevista con más peso que el que cabe (k·w/Σw > 1) entra seguro y el resto se reparte entre las
    demás. Con 120 de unas 260 entrevistas por barómetro, el sorteo secuencial (numpy.random.choice sin reemplazo)
    comprime los pesos: deja a las mujeres jóvenes, que pesan más, unos tres puntos por debajo de su parte."""
    w = np.asarray(w, float)
    pi = k * w / w.sum()
    fijo = np.zeros(len(w), bool)
    while (pi[~fijo] > 1).any():
        fijo |= pi >= 1
        pi[fijo] = 1
        pi[~fijo] = (k - fijo.sum()) * w[~fijo] / w[~fijo].sum()
    orden = rng.permutation(len(w))
    acum = np.cumsum(pi[orden])
    elegidos = orden[np.minimum(np.searchsorted(acum, rng.uniform() + np.arange(k), side='right'), len(w) - 1)]
    assert len(set(elegidos.tolist())) == k
    return elegidos


def dato_media(r):
    return {'v': round(r['v'], 3), 'lo': round(r['lo'], 3), 'hi': round(r['hi'], 3), 'n': int(r['n'])}


def dato_pct(r):
    return {'v': round(r['v'], 1), 'lo': round(r['lo'], 1), 'hi': round(r['hi'], 1), 'n': int(r['n'])}


def cifras(d, j, u, ult, a21, C):
    """Las cifras del texto. Mismo cálculo que el de los borradores del guion (edición v2026-10)."""
    PER = [('21', a21, 'en 2021'), ('ult', ult, 'en el último año')]
    C.texto('entrevistas_jovenes', miles(len(j)), 'Entrevistas a personas de 18 a 24 años en toda la serie')
    C.texto('jovenes_por_barometro', miles(len(j) / d.mes.nunique()), 'Entrevistas de 18 a 24 años por barómetro (media)')
    C.texto('barometros', d.mes.nunique(), 'Barómetros de la serie'); C.texto('primer_mes', mes_largo(d.mes.min()), 'Primer barómetro'); C.texto('ultimo_mes', mes_largo(d.mes.max()), 'Último barómetro')
    C.texto('ult_desde', mes_largo(u[0]), 'Inicio del «último año»'); C.texto('ult_hasta', mes_largo(u[-1]), 'Fin del «último año»')
    for per, df, cuando in PER:
        for g in EG:
            k = clave(g); M = {}
            for sx, s, nom in SX:
                x = df[(df.eg == g) & (df.sx == sx)]
                M[s] = media(x, 'ideologia', W)
                C.media(f'ideo_{s}_{k}_{per}', M[s], f'Autoubicación media (1-10), {nom} de {g}, {cuando}')
                C.pct(f'der_{s}_{k}_{per}', pct(x, x.bl == 'der', W), f'Se sitúa en la derecha (7-10), {nom} de {g}, {cuando}; base: todos')
                C.pct(f'izq_{s}_{k}_{per}', pct(x, x.bl == 'izq', W), f'Se sitúa en la izquierda (1-4), {nom} de {g}, {cuando}; base: todos')
                C.pct(f'sin_{s}_{k}_{per}', pct(x, x.bl == 'sin', W), f'No se sitúa en la escala, {nom} de {g}, {cuando}')
                C.pct(f'cat_{s}_{k}_{per}', pct(x, x.cat, W), f'Se declara católico (practicante o no), {nom} de {g}, {cuando}')
                C.pct(f'prac_{s}_{k}_{per}', pct(x, x.prac, W), f'Católico practicante, {nom} de {g}, {cuando}')
                C.texto(f'n_{s}_{k}_{per}', miles(len(x)), f'Entrevistas, {nom} de {g}, {cuando}', len(x))
                C.media(f'ideo_sp_{s}_{k}_{per}', media(x, 'ideologia', 'uno'), f'Autoubicación media SIN PONDERAR, {nom} de {g}, {cuando}')
            v, mg = dif(M['h'], M['m'])
            C.puntos(f'brecha_{k}_{per}', v, f'Brecha hombres − mujeres en la media, {g}, {cuando}', 2, pm=mg)
            C.puntos(f'brecha_mg_{k}_{per}', mg, f'Margen (±) de la brecha, {g}, {cuando}', 2)
            x = df[df.eg == g]
            C.pct(f'cat_{k}_{per}', pct(x, x.cat, W), f'Se declara católico, {g}, {cuando}'); C.pct(f'prac_{k}_{per}', pct(x, x.prac, W), f'Católico practicante, {g}, {cuando}')
        hj = media(df[(df.eg == '18-24') & (df.sx == 'Hombre')], 'ideologia', W); hv = media(df[(df.eg == '65 y más') & (df.sx == 'Hombre')], 'ideologia', W)
        v, mg = dif(hj, hv); C.puntos(f'nietos_abuelos_{per}', v, f'Hombres de 18-24 menos hombres de 65 y más, media, {cuando}', 2, signo=True, pm=mg)
        C.puntos(f'nietos_abuelos_mg_{per}', mg, f'Margen (±) de esa diferencia, {cuando}', 2)
        sp = dif(media(df[(df.eg == '18-24') & (df.sx == 'Hombre')], 'ideologia', 'uno'), media(df[(df.eg == '18-24') & (df.sx == 'Mujer')], 'ideologia', 'uno'))
        C.puntos(f'brecha_sp_18_24_{per}', sp[0], f'Brecha hombres − mujeres SIN PONDERAR, 18-24, {cuando}', 2, pm=sp[1])
        # la referencia: la media de todos los entrevistados, y a cuánto quedan de ella los jóvenes
        todos = media(df, 'ideologia', W)
        C.media(f'ideo_todos_{per}', todos, f'Autoubicación media (1-10) de todos los entrevistados, {cuando}')
        mj = media(df[(df.eg == '18-24') & (df.sx == 'Mujer')], 'ideologia', W)
        v, mg = dif(hj, todos); C.puntos(f'dist_pais_h_{per}', v, f'Hombres de 18-24 menos la media de todos los entrevistados, {cuando}', 2, signo=True, pm=mg)
        v, mg = dif(mj, todos); C.puntos(f'dist_pais_m_{per}', v, f'Mujeres de 18-24 menos la media de todos los entrevistados, {cuando}', 2, signo=True, pm=mg)
    # semestres: serie y extremos
    filas = []
    for g in EG:
        for s_, gs in d[d.eg == g].groupby('sem'):
            M = {}
            for sx, s, nom in SX:
                x = gs[gs.sx == sx]; M[s] = media(x, 'ideologia', W)
                filas.append({'edad': g, 'semestre': s_, 'sexo': nom, 'media': round(M[s]['v'], 3), 'lo': round(M[s]['lo'], 3), 'hi': round(M[s]['hi'], 3),
                              'n_ideologia': M[s]['n'], 'n': len(x), 'barometros': x.mes.nunique(), 'media_sin_ponderar': round(media(x, 'ideologia', 'uno')['v'], 3)})
            v, mg = dif(M['h'], M['m'])
            filas.append({'edad': g, 'semestre': s_, 'sexo': 'brecha', 'media': round(v, 3), 'lo': round(v - mg, 3), 'hi': round(v + mg, 3)})
    S = pd.DataFrame(filas)
    sj = S[(S.edad == '18-24')]
    for sx, s, nom in SX:
        x = sj[sj.sexo == nom].sort_values('semestre')
        for et, r in [('s_ini', x.iloc[0]), ('s_fin', x.iloc[-1]), ('s_2023s2', x[x.semestre == '2023-S2'].iloc[0]), ('s_2024s1', x[x.semestre == '2024-S1'].iloc[0])]:
            C.texto(f'ideo_{s}_{et}', es(r['media'], 2), f'Autoubicación media, {nom} de 18-24, {r.semestre} ({int(r.n_ideologia)} entrevistas, {int(r.barometros)} barómetros)', r['media'],
                    escala=True, ic=(r['lo'], r['hi']), nm=r['n_ideologia'])
    b = sj[sj.sexo == 'brecha'].sort_values('semestre')
    C.texto('brecha_s_ini', es(b.iloc[0]['media'], 2), f'Brecha hombres − mujeres de 18-24, {b.iloc[0].semestre}', b.iloc[0]['media'], escala=True, ic=(b.iloc[0]['lo'], b.iloc[0]['hi']))
    C.texto('brecha_s_fin', es(b.iloc[-1]['media'], 2), f'Brecha hombres − mujeres de 18-24, {b.iloc[-1].semestre}', b.iloc[-1]['media'], escala=True, ic=(b.iloc[-1]['lo'], b.iloc[-1]['hi']))
    for et, sem_ in [('2023s2', '2023-S2'), ('2024s1', '2024-S1')]:
        r = b[b.semestre == sem_].iloc[0]
        C.texto(f'brecha_s_{et}', es(r['media'], 2), f'Brecha hombres − mujeres de 18-24, {sem_}', float(r['media']), escala=True, ic=(r['lo'], r['hi']))
    for r_ in sj.itertuples():
        k_ = r_.semestre.replace('-', '').lower()
        if r_.sexo == 'brecha':
            C.texto(f'brecha_sem_{k_}', es(r_.media, 2), f'Brecha hombres − mujeres de 18-24, {r_.semestre} (margen {es(r_.lo, 2)}–{es(r_.hi, 2)})', float(r_.media),
                    escala=True, ic=(r_.lo, r_.hi))
        else:
            C.texto(f'ideo_{r_.sexo[0]}_sem_{k_}', es(r_.media, 2), f'Autoubicación media, {r_.sexo} de 18-24, {r_.semestre} (margen {es(r_.lo, 2)}–{es(r_.hi, 2)}; {int(r_.n_ideologia)} entrevistas)', float(r_.media),
                    escala=True, ic=(r_.lo, r_.hi), nm=r_.n_ideologia)
    meseta = b[(b.semestre >= '2022-S2') & (b.semestre <= '2025-S2')]
    rmin, rmax = meseta.loc[meseta['media'].idxmin()], meseta.loc[meseta['media'].idxmax()]
    C.texto('meseta_min', es(meseta['media'].min(), 2), 'Brecha semestral más baja entre 2022-S2 y 2025-S2', float(meseta['media'].min()), escala=True, ic=(rmin['lo'], rmin['hi']))
    C.texto('meseta_max', es(meseta['media'].max(), 2), 'Brecha semestral más alta entre 2022-S2 y 2025-S2', float(meseta['media'].max()), escala=True, ic=(rmax['lo'], rmax['hi']))
    C.texto('meseta_semestres', len(meseta), 'Semestres entre 2022-S2 y 2025-S2')
    for an, ga in j.groupby('anio'):
        mh, mm_ = media(ga[ga.sx == 'Hombre'], 'ideologia', W), media(ga[ga.sx == 'Mujer'], 'ideologia', W)
        v_, mg_ = dif(mh, mm_)
        C.puntos(f'brecha_18_24_a{an}', v_, f'Brecha hombres − mujeres de 18-24, año {an}', 2, pm=mg_); C.puntos(f'brecha_mg_18_24_a{an}', mg_, f'Margen (±) de la brecha, año {an}', 2)
    a25 = j[j.anio == '2025']; ul = j[j.mes.isin(u)]
    d1 = dif(media(ul[ul.sx == 'Hombre'], 'ideologia', W), media(ul[ul.sx == 'Mujer'], 'ideologia', W)); d0 = dif(media(a25[a25.sx == 'Hombre'], 'ideologia', W), media(a25[a25.sx == 'Mujer'], 'ideologia', W))
    C.puntos('salto_2026', d1[0] - d0[0], 'Brecha del último año menos brecha de 2025 (comparten noviembre y diciembre de 2025)', 2, signo=True, pm=math.hypot(d1[1], d0[1]))
    C.puntos('salto_2026_mg', math.hypot(d1[1], d0[1]), 'Margen (±) aproximado de esa diferencia', 2)
    mes_ = j[(j['sem'] >= '2022-S2') & (j['sem'] <= '2025-S2')]; a26 = j[j.anio == '2026']
    dm = dif(media(mes_[mes_.sx == 'Hombre'], 'ideologia', W), media(mes_[mes_.sx == 'Mujer'], 'ideologia', W)); d26 = dif(media(a26[a26.sx == 'Hombre'], 'ideologia', W), media(a26[a26.sx == 'Mujer'], 'ideologia', W))
    C.puntos('brecha_previos', dm[0], 'Brecha hombres − mujeres de 18-24 con todas las entrevistas de 2022-S2 a 2025-S2', 2, pm=dm[1]); C.puntos('brecha_previos_mg', dm[1], 'Margen (±) de esa brecha', 2)
    C.puntos('salto_2026_previos', d26[0] - dm[0], 'Brecha de 2026 (enero-octubre) menos brecha de 2022-S2 a 2025-S2', 2, signo=True, pm=math.hypot(d26[1], dm[1])); C.puntos('salto_2026_previos_mg', math.hypot(d26[1], dm[1]), 'Margen (±) de esa diferencia', 2)
    for sx_, s_ in [('Hombre', 'h'), ('Mujer', 'm')]:
        C.media(f'ideo_{s_}_previos', media(mes_[mes_.sx == sx_], 'ideologia', W), f'Autoubicación media de {"hombres" if s_ == "h" else "mujeres"} de 18-24, 2022-S2 a 2025-S2')
        C.media(f'ideo_{s_}_a2026', media(a26[a26.sx == sx_], 'ideologia', W), f'Autoubicación media de {"hombres" if s_ == "h" else "mujeres"} de 18-24, 2026 (enero-octubre)')
        C.media(f'ideo_sp_{s_}_a2026', media(a26[a26.sx == sx_], 'ideologia', 'uno'), 'Lo mismo, sin ponderar'); C.media(f'ideo_sp_{s_}_previos', media(mes_[mes_.sx == sx_], 'ideologia', 'uno'), 'Lo mismo en 2022-S2 a 2025-S2, sin ponderar')
    # niveles por año (para situar el desplazamiento de 2024 y la vuelta de ellas en 2026)
    for an in ['2022', '2023', '2024', '2025']:
        ga = j[j.anio == an]
        for sx_, s_ in [('Hombre', 'h'), ('Mujer', 'm')]:
            nom_ = 'hombres' if s_ == 'h' else 'mujeres'
            C.media(f'ideo_{s_}_a{an}', media(ga[ga.sx == sx_], 'ideologia', W), f'Autoubicación media de {nom_} de 18-24, año {an}')
            C.media(f'ideo_sp_{s_}_a{an}', media(ga[ga.sx == sx_], 'ideologia', 'uno'), 'Lo mismo, sin ponderar')
    may = d[d.edad >= 45]
    for an in ['2023', '2024']:
        C.media(f'ideo_45_mas_a{an}', media(may[may.anio == an], 'ideologia', W), f'Autoubicación media de los de 45 y más, año {an}')
        C.media(f'ideo_sp_45_mas_a{an}', media(may[may.anio == an], 'ideologia', 'uno'), 'Lo mismo, sin ponderar')
    for sx_, s_ in [('Hombre', 'h'), ('Mujer', 'm')]:
        for g_ in EG:
            x = d[(d.eg == g_) & (d.sx == sx_)]
            C.puntos(f'desp24_sp_{s_}_{clave(g_)}', media(x[x.anio == '2024'], 'ideologia', 'uno')['v'] - media(x[x.anio == '2023'], 'ideologia', 'uno')['v'],
                     f'Cambio de la media sin ponderar entre 2023 y 2024, {"hombres" if s_ == "h" else "mujeres"} de {g_}', 2, signo=True)
        # cambio neto de 2021 al último año (con margen) y de 2021 a 2026 con cada ponderación
        x21, xu, x26 = a21[(a21.eg == '18-24') & (a21.sx == sx_)], ul[ul.sx == sx_], a26[a26.sx == sx_]
        v_, mg_ = dif(media(xu, 'ideologia', W), media(x21, 'ideologia', W))
        C.puntos(f'neto_{s_}_21_ult', v_, f'Cambio de la media de {"hombres" if s_ == "h" else "mujeres"} de 18-24 entre 2021 y el último año', 2, signo=True, pm=mg_)
        C.puntos(f'neto_mg_{s_}_21_ult', mg_, 'Margen (±) de ese cambio', 2)
        for w_, k_ in [('peso_estudios', 'hom'), ('uno', 'sp'), ('peso', 'cis'), ('peso_aut', 'aut')]:
            C.puntos(f'neto_{k_}_{s_}_21_26', media(x26, 'ideologia', w_)['v'] - media(x21, 'ideologia', w_)['v'], f'Cambio entre 2021 y 2026, ponderación {k_}', 2, signo=True)
    d21 = dif(media(a21[(a21.eg == '18-24') & (a21.sx == 'Hombre')], 'ideologia', W), media(a21[(a21.eg == '18-24') & (a21.sx == 'Mujer')], 'ideologia', W))
    C.puntos('salto_total', d1[0] - d21[0], 'Brecha del último año menos brecha de 2021', 2, signo=True, pm=math.hypot(d1[1], d21[1])); C.puntos('salto_total_mg', math.hypot(d1[1], d21[1]), 'Margen (±) de esa diferencia', 2)
    C.texto('semestre_fin', b.iloc[-1].semestre, 'Último semestre'); C.texto('semestre_fin_barometros', int(sj[sj.sexo == 'hombres'].sort_values('semestre').iloc[-1].barometros), 'Barómetros del último semestre')
    C.texto('semestres_brecha_crece', int((b['media'].diff().dropna() > 0).sum()), 'Semestres en los que la brecha de 18-24 sube respecto al anterior', None)
    C.texto('semestres_total', len(b) - 1, 'Comparaciones entre semestres consecutivos')
    # cohortes (año de nacimiento aproximado = año de la entrevista − edad)
    for nombre, lo, hi in COHORTES:
        for sx, s, nom in SX:
            g0 = d[(d.nac >= lo) & (d.nac <= hi) & (d.sx == sx)]
            k = nombre.replace('-', '_')
            C.media(f'coh_{s}_{k}_21', media(g0[g0.anio == '2021'], 'ideologia', W), f'Autoubicación media, {nom} nacidos en {nombre}, en 2021')
            C.media(f'coh_{s}_{k}_ult', media(g0[g0.mes.isin(u)], 'ideologia', W), f'Autoubicación media, {nom} nacidos en {nombre}, en el último año')
    # religión dentro de cada bloque ideológico, 18-24, y contrafactual
    ini = j[j.anio.isin(['2021', '2022'])]; fin = j[j.anio.isin(['2025', '2026'])]
    for b_ in BL + ['sin']:
        C.pct(f'cat_j_{b_}_ini', pct(ini[ini.bl == b_], ini[ini.bl == b_].cat, W), f'Católicos entre los de 18-24 de {BL_NOMBRE[b_]}, 2021-2022')
        C.pct(f'cat_j_{b_}_fin', pct(fin[fin.bl == b_], fin[fin.bl == b_].cat, W), f'Católicos entre los de 18-24 de {BL_NOMBRE[b_]}, 2025-2026')
    for sx, s, nom in SX:
        i_, f_ = ini[ini.sx == sx], fin[fin.sx == sx]
        C.pct(f'cat_{s}_j_ini', pct(i_, i_.cat, W), f'Católicos, {nom} de 18-24, 2021-2022'); C.pct(f'cat_{s}_j_fin', pct(f_, f_.cat, W), f'Católicos, {nom} de 18-24, 2025-2026')
        # contrafactual: tasas de 2025-26 dentro de cada bloque, con el reparto ideológico de 2021-22
        cf = sum(pct(i_, i_.bl == b_, W)['v'] / 100 * (pct(f_[f_.bl == b_], f_[f_.bl == b_].cat, W)['v'] or 0) for b_ in BL + ['sin'])
        C.texto(f'cat_{s}_j_contrafactual', es(cf) + ' %', f'Católicos entre {nom} de 18-24 en 2025-2026 si el reparto ideológico fuese el de 2021-2022', cf)
        real = pct(f_, f_.cat, W)['v'] - pct(i_, i_.cat, W)['v']
        C.puntos(f'cat_{s}_j_subida', real, f'Subida de católicos, {nom} de 18-24, de 2021-2022 a 2025-2026 (puntos)', 1, signo=True)
        C.puntos(f'cat_{s}_j_subida_composicion', pct(f_, f_.cat, W)['v'] - cf, 'Parte de esa subida que se debe al cambio de reparto ideológico (puntos)', 1, signo=True)
        for b_ in BL:
            C.pct(f'cat_{s}_{b_}_ini', pct(i_[i_.bl == b_], i_[i_.bl == b_].cat, W), f'Católicos entre {nom} de 18-24 de {BL_NOMBRE[b_]}, 2021-2022')
            C.pct(f'cat_{s}_{b_}_fin', pct(f_[f_.bl == b_], f_[f_.bl == b_].cat, W), f'Católicos entre {nom} de 18-24 de {BL_NOMBRE[b_]}, 2025-2026')
        for b_ in BL:
            C.pct(f'peso_{b_}_{s}_j_ini', pct(i_, i_.bl == b_, W), f'{nom} de 18-24 en {BL_NOMBRE[b_]}, 2021-2022'); C.pct(f'peso_{b_}_{s}_j_fin', pct(f_, f_.bl == b_, W), f'{nom} de 18-24 en {BL_NOMBRE[b_]}, 2025-2026')
    # muestra: mujeres entre los entrevistados de 18-24 (sin ponderar) y cambios dentro de cada tramo de método
    for an in ['2021', '2026']:
        x = j[j.anio == an]
        C.pct(f'mujeres_muestra_{an}', pct(x, x.sx == 'Mujer', 'uno'), f'Mujeres entre los entrevistados de 18-24, sin ponderar, {an}')
    x = j[j.mes.isin(u)]; C.pct('mujeres_muestra_ult', pct(x, x.sx == 'Mujer', 'uno'), 'Mujeres entre los entrevistados de 18-24, sin ponderar, último año')
    for sx, s, nom in SX:
        v = lambda k_: C.c[f'ideo_{s}_{k_}']['v']
        C.puntos(f'tramo1_{s}', v('s_2023s2') - v('s_ini'), f'Cambio de la media de {nom} de 18-24 entre 2021-S1 y 2023-S2 (antes de los cambios de método)', 2, signo=True)
        C.puntos(f'tramo2_{s}', v('s_fin') - v('s_2024s1'), f'Cambio de la media de {nom} de 18-24 entre 2024-S1 y el último semestre', 2, signo=True)
        C.puntos(f'escalon_{s}', v('s_2024s1') - v('s_2023s2'), f'Escalón de {nom} de 18-24 entre 2023-S2 y 2024-S1 (coincide con R22 y R20)', 2, signo=True)
        xs = S[(S.edad == '18-24') & (S.sexo == nom)].sort_values('semestre').set_index('semestre')
        C.puntos(f'escalon_sp_{s}', xs.loc['2024-S1', 'media_sin_ponderar'] - xs.loc['2023-S2', 'media_sin_ponderar'], f'El mismo escalón sin ponderar, {nom}', 2, signo=True)
        C.puntos(f'total_sp_{s}', xs.iloc[-1]['media_sin_ponderar'] - xs.iloc[0]['media_sin_ponderar'], f'Cambio sin ponderar de {nom} de 18-24 entre 2021-S1 y el último semestre', 2, signo=True)
        C.puntos(f'total_{s}', v('s_fin') - v('s_ini'), f'Cambio ponderado de {nom} de 18-24 entre 2021-S1 y el último semestre', 2, signo=True)
    resto = d[d.eg != '18-24']
    C.media('ideo_resto_2023s2', media(resto[resto['sem'] == '2023-S2'], 'ideologia', W), 'Autoubicación media de los de 25 y más, 2023-S2')
    C.media('ideo_resto_2024s1', media(resto[resto['sem'] == '2024-S1'], 'ideologia', W), 'Autoubicación media de los de 25 y más, 2024-S1')
    sm = S[(S.edad == '18-24') & S.sexo.isin(['hombres', 'mujeres'])]
    C.texto('n_semestre_min', miles(sm['n'].min()), 'Mínimo de entrevistas por sexo y semestre, 18-24', int(sm['n'].min())); C.texto('n_semestre_max', miles(sm['n'].max()), 'Máximo de entrevistas por sexo y semestre, 18-24', int(sm['n'].max()))
    for et, sem_ in [('2021s1', '2021-S1'), ('2026s1', '2026-S1')]:
        x = j[(j['sem'] == sem_) & (j.sx == 'Mujer')]; w_ = x[W].to_numpy()
        C.texto(f'peso_medio_m_{et}', es(w_.mean(), 2), f'Peso medio de una entrevista a una mujer de 18-24, {sem_}', float(w_.mean()))
    nefs = {sem_: (lambda w_: w_.sum() ** 2 / (w_ ** 2).sum())(g_[W].to_numpy()) for sem_, g_ in j[j.sx == 'Mujer'].groupby('sem')}
    C.texto('nef_m_min', miles(min(nefs.values())), f'Menor tamaño efectivo de la muestra de mujeres de 18-24 en un semestre ({min(nefs, key=nefs.get)})', float(min(nefs.values())))
    # sensibilidad a la ponderación: la misma serie con cuatro pesos
    PESOS = [('peso_estudios', 'hom', 'homogénea con estudios'), ('uno', 'sp', 'sin ponderar'), ('peso', 'cis', 'peso del CIS'), ('peso_aut', 'aut', 'autonómica sin estudios')]
    sens = []
    for sem_, x in j.groupby('sem'):
        for w_, k_, nom_ in PESOS:
            mh, mm_ = media(x[x.sx == 'Hombre'], 'ideologia', w_), media(x[x.sx == 'Mujer'], 'ideologia', w_)
            sens.append({'semestre': sem_, 'peso': nom_, 'clave': k_, 'hombres': round(mh['v'], 3), 'mujeres': round(mm_['v'], 3), 'brecha': round(mh['v'] - mm_['v'], 3),
                         'n_efectivo_hombres': round(mh['nef']), 'n_efectivo_mujeres': round(mm_['nef'])})
    SE = pd.DataFrame(sens)
    for w_, k_, nom_ in PESOS:
        x = SE[SE.clave == k_].set_index('semestre')
        for sem_ in ['2021-S1', '2022-S2', '2024-S2', '2025-S1', '2025-S2', '2026-S1', '2026-S2']:
            C.texto(f"brecha_{k_}_{sem_.replace('-', '').lower()}", es(x.loc[sem_, 'brecha'], 2), f'Brecha hombres − mujeres de 18-24, {sem_}, ponderación {nom_}', float(x.loc[sem_, 'brecha']), escala=True)
        C.puntos(f'esc_{k_}_h', x.loc['2024-S1', 'hombres'] - x.loc['2023-S2', 'hombres'], f'Escalón de los hombres entre 2023-S2 y 2024-S1, ponderación {nom_}', 2, signo=True)
        C.puntos(f'esc_{k_}_m', x.loc['2024-S1', 'mujeres'] - x.loc['2023-S2', 'mujeres'], f'Escalón de las mujeres entre 2023-S2 y 2024-S1, ponderación {nom_}', 2, signo=True)
        C.texto(f'rugosidad_{k_}', es(x.brecha.diff().std(), 3), f'Desviación típica de los cambios de la brecha entre semestres, ponderación {nom_}', float(x.brecha.diff().std()))
        C.texto(f'nef_m_min_{k_}', miles(x.n_efectivo_mujeres.min()), f'Menor tamaño efectivo semestral de las mujeres de 18-24, ponderación {nom_}', int(x.n_efectivo_mujeres.min()))
        a26_ = j[j.anio == '2026']; pv_ = j[(j['sem'] >= '2022-S2') & (j['sem'] <= '2025-S2')]
        g26 = media(a26_[a26_.sx == 'Hombre'], 'ideologia', w_)['v'] - media(a26_[a26_.sx == 'Mujer'], 'ideologia', w_)['v']
        gpv = media(pv_[pv_.sx == 'Hombre'], 'ideologia', w_)['v'] - media(pv_[pv_.sx == 'Mujer'], 'ideologia', w_)['v']
        g21 = media(a21[(a21.eg == '18-24') & (a21.sx == 'Hombre')], 'ideologia', w_)['v'] - media(a21[(a21.eg == '18-24') & (a21.sx == 'Mujer')], 'ideologia', w_)['v']
        C.puntos(f'brecha_{k_}_a2021', g21, f'Brecha de 2021, ponderación {nom_}', 2); C.puntos(f'brecha_{k_}_previos', gpv, f'Brecha de 2022-S2 a 2025-S2, ponderación {nom_}', 2); C.puntos(f'brecha_{k_}_a2026', g26, f'Brecha de 2026 (enero-octubre), ponderación {nom_}', 2)
    # el desplazamiento de 2024, trimestre a trimestre, y cuánto se debe a la ponderación
    d['tri'] = d.anio + '-T' + ((d.mes.str[5:].astype(int) - 1) // 3 + 1).astype(str)
    for t_, x in d[(d.eg == '18-24') & d.anio.isin(['2023', '2024'])].groupby('tri'):
        for sx_, s_, nom_ in SX:
            y = x[x.sx == sx_]; ms = media(y, 'ideologia', 'uno')
            if t_ in ('2023-T3', '2024-T3'):
                C.texto(f"ideo_sp_{s_}_{t_.replace('-', '').lower()}", es(ms['v'], 2), f'Autoubicación media sin ponderar, {nom_} de 18-24, {t_} ({ms["n"]} entrevistas)', float(ms['v']),
                        escala=True, ic=(ms['lo'], ms['hi']), nm=ms['n'])
    for s_ in ['h', 'm']:
        C.puntos(f'escalon_metodo_{s_}', C.c[f'esc_hom_{s_}']['v'] - C.c[f'esc_aut_{s_}']['v'], f'Parte del desplazamiento de 2024 que no aparece con una ponderación sin estudios ({"hombres" if s_ == "h" else "mujeres"})', 2)
    # 2024-2025 frente a 2026 (después del cambio de ponderación de enero de 2024)
    p2 = j[j.anio.isin(['2024', '2025'])]
    for sx_, s_, nom_ in SX:
        C.media(f'ideo_{s_}_2024_2025', media(p2[p2.sx == sx_], 'ideologia', W), f'Autoubicación media de {nom_} de 18-24, 2024 y 2025')
        C.media(f'ideo_sp_{s_}_2024_2025', media(p2[p2.sx == sx_], 'ideologia', 'uno'), 'Lo mismo, sin ponderar')
    for an in ['2024', '2026']:
        x = d[(d.eg == '65 y más') & (d.anio == an) & (d.sx == 'Hombre')]
        C.media(f'ideo_h_65_mas_a{an}', media(x, 'ideologia', W), f'Autoubicación media de hombres de 65 y más, año {an}')
    C.puntos('nietos_abuelos_abs_ult', abs(C.c['nietos_abuelos_ult']['v']), 'Distancia entre hombres de 18-24 y de 65 y más, último año (puntos)', 2, pm=C.c['nietos_abuelos_mg_ult']['v'])
    # la brecha por generaciones (año de nacimiento aproximado)
    for nombre, lo, hi in COHORTES:
        k = nombre.replace('-', '_'); g0 = d[(d.nac >= lo) & (d.nac <= hi)]
        for per, df in [('21', g0[g0.anio == '2021']), ('ult', g0[g0.mes.isin(u)])]:
            v_, mg_ = dif(media(df[df.sx == 'Hombre'], 'ideologia', W), media(df[df.sx == 'Mujer'], 'ideologia', W))
            C.puntos(f'brecha_coh_{k}_{per}', v_, f'Brecha hombres − mujeres entre los nacidos en {nombre}, {"en 2021" if per == "21" else "último año"}', 2, pm=mg_); C.puntos(f'brecha_coh_mg_{k}_{per}', mg_, 'Margen (±) de esa brecha', 2)
        # cuánto se abre dentro de cada generación (la más joven solo tenía 18 años en 2021: no se compara)
        if nombre != COHORTES[-1][0]:
            a_, b_ = C.c[f'brecha_coh_{k}_21'], C.c[f'brecha_coh_{k}_ult']
            C.puntos(f'salto_coh_{k}', b_['v'] - a_['v'], f'Brecha del último año menos brecha de 2021 entre los nacidos en {nombre}', 2, signo=True, pm=math.hypot(a_['pm'], b_['pm']))
            C.puntos(f'salto_coh_mg_{k}', math.hypot(a_['pm'], b_['pm']), 'Margen (±) de esa diferencia', 2)
    # misma edad, distinta generación: los nacidos en 1997-2002 en 2021 (19-24 años) y los nacidos desde 2003 ahora (18-23)
    a_, b_ = C.c['brecha_coh_1997_2002_21'], C.c['brecha_coh_2003_2008_ult']
    C.puntos('salto_misma_edad', b_['v'] - a_['v'], 'Brecha de los nacidos desde 2003 en el último año (18-23 años) menos la de los nacidos en 1997-2002 en 2021 (19-24 años)', 2, signo=True, pm=math.hypot(a_['pm'], b_['pm']))
    C.puntos('salto_misma_edad_mg', math.hypot(a_['pm'], b_['pm']), 'Margen (±) de esa diferencia', 2)
    # católicos: diferencia entre ellos y ellas, y la descomposición sin ponderar
    for per in ['21', 'ult']:
        C.puntos(f'cat_dif_hm_{per}', C.c[f'cat_h_18_24_{per}']['v'] - C.c[f'cat_m_18_24_{per}']['v'], f'Católicos de 18-24: hombres menos mujeres, {"2021" if per == "21" else "último año"} (puntos)', 1, signo=True)
    ih, fh = ini[ini.sx == 'Hombre'], fin[fin.sx == 'Hombre']
    cf_sp = sum(pct(ih, ih.bl == b_, 'uno')['v'] / 100 * (pct(fh[fh.bl == b_], fh[fh.bl == b_].cat, 'uno')['v'] or 0) for b_ in BL + ['sin'])
    C.pct('cat_h_j_ini_sp', pct(ih, ih.cat, 'uno'), 'Católicos, hombres de 18-24, 2021-2022, sin ponderar'); C.pct('cat_h_j_fin_sp', pct(fh, fh.cat, 'uno'), 'Católicos, hombres de 18-24, 2025-2026, sin ponderar')
    C.texto('cat_h_j_contrafactual_sp', es(cf_sp) + ' %', 'El contrafactual de reparto ideológico, sin ponderar', cf_sp)
    # la misma cuenta al revés (tasas de 2021-22 con el reparto de 2025-26): cuánto depende del orden
    cf_inv = sum(pct(fh, fh.bl == b_, W)['v'] / 100 * (pct(ih[ih.bl == b_], ih[ih.bl == b_].cat, W)['v'] or 0) for b_ in BL + ['sin'])
    C.texto('cat_h_j_contrafactual_inv', es(cf_inv) + ' %', 'Católicos entre hombres de 18-24 en 2021-2022 si el reparto ideológico fuese el de 2025-2026', cf_inv)
    C.puntos('cat_h_j_subida_composicion_inv', cf_inv - pct(ih, ih.cat, W)['v'], 'Parte de la subida que se debe al reparto ideológico, con la cuenta al revés (puntos)', 1, signo=True)
    C.pct('cat_h_centro_ini_sp', pct(ih[ih.bl == 'centro'], ih[ih.bl == 'centro'].cat, 'uno'), 'Católicos entre hombres de 18-24 de centro, 2021-2022, sin ponderar')
    C.pct('cat_h_centro_fin_sp', pct(fh[fh.bl == 'centro'], fh[fh.bl == 'centro'].cat, 'uno'), 'Católicos entre hombres de 18-24 de centro, 2025-2026, sin ponderar')
    for an in ['2021', '2026']:
        x = d[d.anio == an]; sup = x.estudios.astype(str).eq('Superiores')
        C.pct(f'superiores_muestra_{an}', pct(x, sup, 'uno'), f'Entrevistados con estudios superiores, toda la muestra sin ponderar, {an}')
        C.pct(f'superiores_hom_{an}', pct(x, sup, W), f'Entrevistados con estudios superiores, toda la muestra con la ponderación homogénea, {an}')
        C.pct(f'superiores_aut_{an}', pct(x, sup, 'peso_aut'), f'Entrevistados con estudios superiores, toda la muestra con la ponderación autonómica, {an}')
    return S


def leer_preelectoral(ruta_zip):
    """Microdatos de un preelectoral del CIS (MDNNNN.zip, con un CSV comprimido dentro): sexo, edad, escala
    ideológica y peso. Devuelve el estudio y sus datos, con las mismas columnas que los barómetros."""
    huella = hashlib.sha256(open(ruta_zip, 'rb').read()).hexdigest()
    with zipfile.ZipFile(ruta_zip) as z:
        interior = [n for n in z.namelist() if n.lower().endswith('.zip') and 'csv' in n.lower()]
        assert len(interior) == 1, (ruta_zip, z.namelist())
        with zipfile.ZipFile(io.BytesIO(z.read(interior[0]))) as zc:
            num = [n for n in zc.namelist() if n.lower().endswith('_num.csv')]
            assert len(num) == 1, (ruta_zip, zc.namelist())
            estudio = os.path.basename(num[0]).split('_')[0]
            P = PREELECTORALES[estudio]
            nombre = lambda c: c.split(':')[0].strip().strip('"')
            quiero = {'SEXO', P['edad'], 'ESCIDEOL', 'PESO', 'RELIGION'}
            d = pd.read_csv(io.BytesIO(zc.read(num[0])), sep=';', encoding='utf-8-sig', low_memory=False,
                            usecols=lambda c: nombre(c) in quiero)
    d.columns = [nombre(c) for c in d.columns]
    assert len(d) == P['entrevistas'], (estudio, len(d))
    d = pd.DataFrame({
        'edad': d[P['edad']].astype(float),
        'sx': d.SEXO.map({1: 'Hombre', 2: 'Mujer'}),
        'ideologia': d.ESCIDEOL.where(d.ESCIDEOL.between(1, 10)).astype(float),
        'peso': d.PESO.astype(str).str.strip().str.replace(',', '.').astype(float),
        # RELIGION: 1, católico practicante; 2, católico no practicante (comprobado con las etiquetas de los dos estudios)
        'cat': d.RELIGION.isin([1, 2]),
        'prac': d.RELIGION.eq(1),
    })
    d['uno'] = 1.0
    assert d.sx.notna().all() and d.peso.gt(0).all(), estudio
    return estudio, huella, d


def preelectorales(rutas, C):
    """La distancia entre hombres y mujeres en los dos preelectorales, con su margen. Cifras pre23_… y pre26_…"""
    out = []
    medias = {}
    for ruta in rutas:
        estudio, huella, d = leer_preelectoral(ruta)
        P = PREELECTORALES[estudio]
        k = P['clave']
        campo = mes_largo(P['hasta'][:7])
        C.texto(f'{k}_entrevistas', miles(len(d)), f'Entrevistas de la encuesta {P["nombre"].lower()} (CIS, estudio {estudio})', len(d))
        C.texto(f'{k}_campo', campo, f'Mes de las entrevistas de la encuesta {P["nombre"].lower()}')
        fila = {'estudio': estudio, 'nombre': P['nombre'], 'desde': P['desde'], 'hasta': P['hasta'], 'entrevistas': len(d),
                'semestre': P['hasta'][:4] + ('-S1' if int(P['hasta'][5:7]) <= 6 else '-S2'), 'sha256': huella}
        for g, (a, b) in {'18_24': (18, 24), '25_34': (25, 34), '65_mas': (65, 200)}.items():
            x = d[d.edad.between(a, b)]
            M = {s: media(x[x.sx == sx], 'ideologia', 'peso') for sx, s, nom in SX}
            v, mg = dif(M['h'], M['m'])
            cuando = f'{P["nombre"].lower()} ({campo})'
            C.puntos(f'{k}_brecha_{g}', v, f'Brecha hombres − mujeres en la media, {g.replace("_mas", " y más").replace("_", "-")}, {cuando}', 2, pm=mg)
            if g == '18_24':
                for sx, s, nom in SX:
                    assert M[s]['n'] >= MINIMO
                    C.media(f'{k}_{s}_18_24', M[s], f'Autoubicación media (1-10), {nom} de 18-24, {cuando}')
                C.texto(f'{k}_jovenes', miles(len(x)), f'Entrevistas a personas de 18 a 24 años, {cuando}', len(x))
                fila.update({'h': dato_media(M['h']), 'm': dato_media(M['m']), 'brecha': {'v': round(v, 3), 'pm': round(mg, 3)}})
                medias[k] = (v, mg)
                # sin ponderar (los dos preelectorales no ponderan igual), la muestra y la religión
                sp = dif(*[media(x[x.sx == sx], 'ideologia', 'uno') for sx, s, nom in SX])
                C.puntos(f'{k}_brecha_sp_18_24', sp[0], f'Brecha hombres − mujeres SIN PONDERAR, 18-24, {cuando}', 2, pm=sp[1])
                medias[k + '_sp'] = sp
                C.pct(f'{k}_mujeres_muestra', pct(x, x.sx == 'Mujer', 'uno'), f'Mujeres entre los entrevistados de 18-24, sin ponderar, {cuando}')
                for sx, s, nom in SX:
                    y = x[x.sx == sx]
                    C.pct(f'{k}_cat_{s}_18_24', pct(y, y.cat, 'peso'), f'Se declara católico (practicante o no), {nom} de 18-24, {cuando}')
                    C.pct(f'{k}_prac_{s}_18_24', pct(y, y.prac, 'peso'), f'Católico practicante, {nom} de 18-24, {cuando}')
                # nietos y abuelos: hombres de 18-24 menos hombres de 65 y más
                hv = media(d[d.edad.between(65, 200) & (d.sx == 'Hombre')], 'ideologia', 'peso')
                assert hv['n'] >= MINIMO
                C.media(f'{k}_h_65_mas', hv, f'Autoubicación media (1-10), hombres de 65 y más, {cuando}')
                va, mga = dif(M['h'], hv)
                assert va > 0, (k, va)  # el guion la escribe sin signo: los jóvenes, a la derecha de los mayores
                C.puntos(f'{k}_nietos_abuelos', va, f'Hombres de 18-24 menos hombres de 65 y más, media, {cuando}', 2, pm=mga)
        out.append(fila)
    v = medias['pre26'][0] - medias['pre23'][0]
    C.puntos('pre_salto', v, 'Brecha de 18-24 en el preelectoral de 2026 menos la del de 2023', 2, signo=True,
             pm=math.hypot(medias['pre26'][1], medias['pre23'][1]))
    C.puntos('pre_salto_mg', math.hypot(medias['pre26'][1], medias['pre23'][1]), 'Margen (±) de esa diferencia', 2)
    C.puntos('pre_salto_sp', medias['pre26_sp'][0] - medias['pre23_sp'][0], 'La misma diferencia, sin ponderar', 2, signo=True,
             pm=math.hypot(medias['pre26_sp'][1], medias['pre23_sp'][1]))
    return sorted(out, key=lambda f: f['hasta'])


def main():
    global RUTA
    ap = argparse.ArgumentParser()
    ap.add_argument('parquet')
    ap.add_argument('preelectorales', nargs=2, metavar='MDNNNN.zip', help='microdatos de los preelectorales 3411 y 3584')
    ap.add_argument('--salida', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'static', 'datos', 'jovenes'))
    a_ = ap.parse_args()
    RUTA = a_.parquet
    os.makedirs(a_.salida, exist_ok=True)
    d = cargar(['religiosidad', 'ccaa', 'peso_ccaa', 'estudios'])
    # ponderación autonómica del CIS (sin ajuste por estudios en toda la serie), reescalada al reparto entre
    # comunidades del peso general. Solo para comprobar que lo esencial no depende de la ponderación.
    gc = d.groupby(['estudio', 'ccaa'], observed=True)
    d['peso_aut'] = (d.peso_ccaa * gc.peso.transform('sum') / gc.peso_ccaa.transform('sum')).fillna(d.peso)
    d['sx'] = d.sexo.astype(str)
    d['cat'] = d.religiosidad.astype(str).isin(CAT); d['prac'] = d.religiosidad.astype(str).eq(CAT[0])
    d['nac'] = d.anio.astype(int) - d.edad
    u = ultimos(d); ult = d[d.mes.isin(u)]; a21 = d[d.anio == '2021']
    j = d[d.eg == '18-24']
    C = Cifras()
    S = cifras(d, j, u, ult, a21, C)
    pre = preelectorales(a_.preelectorales, C)

    def comprobar(r, que):
        assert r['n'] >= MINIMO, f'{que}: {r["n"]} entrevistas'
        return r

    # ---- serie.json: semestres, hombres y mujeres de 18 a 24, y hombres de 65 y más
    semestres = sorted(j['sem'].unique())

    def linea(edad, nom):
        x = S[(S.edad == edad) & (S.sexo == nom)].set_index('semestre').loc[semestres]
        for s_, r in x.iterrows():
            assert r['n_ideologia'] >= MINIMO, (edad, nom, s_)
        return {'v': x['media'].tolist(), 'lo': x['lo'].tolist(), 'hi': x['hi'].tolist(), 'n': [int(k) for k in x['n_ideologia']]}
    bj = S[(S.edad == '18-24') & (S.sexo == 'brecha')].set_index('semestre').loc[semestres]
    ulj = j[j.mes.isin(u)]; a21j = j[j.anio == '2021']

    def momento(df):
        out = {}
        for sx, s, nom in SX:
            out[s] = dato_media(comprobar(media(df[df.sx == sx], 'ideologia', W), f'{nom}'))
        v, mg = dif(media(df[df.sx == 'Hombre'], 'ideologia', W), media(df[df.sx == 'Mujer'], 'ideologia', W))
        out['brecha'] = {'v': round(v, 3), 'pm': round(mg, 3)}
        return out
    h65 = lambda df: dato_media(comprobar(media(df[(df.eg == '65 y más') & (df.sx == 'Hombre')], 'ideologia', W), 'hombres de 65 y más'))
    serie = {
        'semestres': semestres,
        'barometros': [int(j[j['sem'] == s_].mes.nunique()) for s_ in semestres],
        'meses': {s_: sorted(j[j['sem'] == s_].mes.unique().tolist()) for s_ in semestres},
        'jovenes': {'h': linea('18-24', 'hombres'), 'm': linea('18-24', 'mujeres'),
                    'brecha': {'v': bj['media'].tolist(), 'lo': bj['lo'].tolist(), 'hi': bj['hi'].tolist()}},
        'mayores_h': linea('65 y más', 'hombres'),
        # El CIS cambia el enunciado (octubre de 2023) y la definición de estudios con que pondera (enero de 2024):
        # la marca va entre estos dos semestres.
        'metodo': {'antes': '2023-S2', 'despues': '2024-S1'},
        # Contraste: los dos preelectorales del CIS, con su semestre para situarlos junto a la serie.
        'preelectorales': pre,
        'a2021': {**momento(a21j), 'h65': h65(a21)},
        'ultimo': {'desde': u[0], 'hasta': u[-1], **momento(ulj), 'h65': h65(ult)},
        # La referencia de los gráficos: la media de todos los entrevistados (todas las edades, los dos sexos).
        'pais': {'a2021': dato_media(media(a21, 'ideologia', W)), 'ultimo': dato_media(media(ult, 'ideologia', W))},
        'edicion': {'version': EDICION, 'estudios': int(d.mes.nunique()), 'entrevistas': int(len(j)), 'desde': d.mes.min(), 'hasta': d.mes.max()},
    }

    # ---- grupos.json: los gráficos de barras y de filas
    def reparto(df):
        out = {}
        for b_ in BL + ['sin']:
            out[b_] = dato_pct(comprobar(pct(df, df.bl == b_, W), b_))
        return out
    bloques = [{'s': s, 'cuando': cuando, **reparto(df[df.sx == sx])}
               for sx, s, nom in SX for cuando, df in [('2021', a21j), ('ultimo', ulj)]]

    def par_medias(df):
        """Medias de hombres y mujeres y su distancia; None si alguna se queda en menos de 50 entrevistas."""
        mh, mm = media(df[df.sx == 'Hombre'], 'ideologia', W), media(df[df.sx == 'Mujer'], 'ideologia', W)
        if mh['n'] < MINIMO or mm['n'] < MINIMO:
            return None
        v, mg = dif(mh, mm)
        return {'h': dato_media(mh), 'm': dato_media(mm), 'brecha': {'v': round(v, 3), 'pm': round(mg, 3)}}
    edades = [{'g': g, '2021': par_medias(a21[a21.eg == g]), 'ultimo': par_medias(ult[ult.eg == g])} for g in EG]
    generaciones = []
    for nombre, lo, hi in COHORTES:
        g0 = d[(d.nac >= lo) & (d.nac <= hi)]
        generaciones.append({'g': nombre, '2021': par_medias(g0[g0.anio == '2021']), 'ultimo': par_medias(g0[g0.mes.isin(u)]),
                             'edad_2021': [int(g0[g0.anio == '2021'].edad.min()), int(g0[g0.anio == '2021'].edad.max())],
                             'edad_ultimo': [int(g0[g0.mes.isin(u)].edad.min()), int(g0[g0.mes.isin(u)].edad.max())]})
    anios = sorted(d.anio.unique())

    def anual(df):
        out = []
        for a in anios:
            x = df[df.anio == a]; out.append(dato_pct(comprobar(pct(x, x.cat, W), f'católicos {a}')))
        return out
    religion = {
        'anios': anios,
        'meses_ultimo_anio': sorted(d[d.anio == anios[-1]].mes.unique().tolist()),
        'edades': {g: anual(d[d.eg == g]) for g in EG},
        'jovenes': {s: anual(j[j.sx == sx]) for sx, s, nom in SX},
    }
    ini = j[j.anio.isin(['2021', '2022'])]; fin = j[j.anio.isin(['2025', '2026'])]
    religion_ideologia = {
        'periodos': {'ini': ['2021', '2022'], 'fin': ['2025', '2026']},
        **{s: [{'b': b_,
                'ini': dato_pct(comprobar(pct(ini[(ini.sx == sx) & (ini.bl == b_)], ini[(ini.sx == sx) & (ini.bl == b_)].cat, W), b_)),
                'fin': dato_pct(comprobar(pct(fin[(fin.sx == sx) & (fin.bl == b_)], fin[(fin.sx == sx) & (fin.bl == b_)].cat, W), b_)),
                'peso_ini': round(pct(ini[ini.sx == sx], ini[ini.sx == sx].bl == b_, W)['v'], 1),
                'peso_fin': round(pct(fin[fin.sx == sx], fin[fin.sx == sx].bl == b_, W)['v'], 1)} for b_ in BL]
           for sx, s, nom in SX},
    }
    grupos = {'ventana': {'desde': u[0], 'hasta': u[-1]}, 'bloques': bloques, 'edades': edades,
              'generaciones': generaciones, 'religion': religion, 'religion_ideologia': religion_ideologia}

    # ---- puntos.json: entrevistas de 18 a 24 años, elegidas en proporción a la ponderación, igual número por
    # barómetro, semilla fija. Se dibujan en la escala ideológica (0 = no se sitúa).
    rng = np.random.default_rng(SEMILLA)
    filas = []
    for m_ in sorted(j.mes.unique()):
        g = j[j.mes == m_]
        filas.append(g.iloc[pps_sistematico(g[W].to_numpy(float), min(PUNTOS_POR_MES, len(g)), rng)])
    M = pd.concat(filas); M = M.iloc[rng.permutation(len(M))]
    ideo = M.ideologia.fillna(0).round().astype(int)
    assert ideo.between(0, 10).all()
    a21p, ulp = M.anio.eq('2021'), M.mes.isin(u)

    def resumen(mask):
        x = M[mask]; out = {'n': int(len(x)), 'mujeres': round(100 * float(x.sx.eq('Mujer').mean()), 1)}
        for sx, s, nom in SX:
            out[s] = round(float(x[x.sx == sx].ideologia.mean()), 2)
        return out
    puntos = {
        'n': int(len(M)), 'por_mes': PUNTOS_POR_MES, 'semilla': SEMILLA, 'ponderado': True,
        'ideo': ideo.tolist(), 'sexo': [int(x) for x in M.sx.eq('Mujer')],
        'a2021': [int(x) for x in a21p], 'ult': [int(x) for x in ulp],
        'x': [int(x) for x in rng.integers(0, 100, len(M))],
        'en_2021': resumen(a21p), 'en_ultimo': resumen(ulp),
    }
    # La nube tiene que parecerse a las cifras del texto: si la media de un sexo se aleja más de una décima, o la
    # parte de mujeres más de tres puntos de la ponderada, algo va mal.
    for per, df, clave_ in (('en_2021', a21j, '21'), ('en_ultimo', ulj, 'ult')):
        for sx, s, nom in SX:
            assert abs(puntos[per][s] - C.c[f'ideo_{s}_18_24_{clave_}']['v']) <= 0.1, (per, s, puntos[per][s], C.c[f'ideo_{s}_18_24_{clave_}']['v'])
        pm_ = pct(df, df.sx == 'Mujer', W)['v']
        assert abs(puntos[per]['mujeres'] - pm_) <= 3, (per, puntos[per]['mujeres'], pm_)
    C.texto('puntos_por_barometro', PUNTOS_POR_MES, 'Puntos de la nube por barómetro')
    C.texto('puntos', miles(len(M)), 'Puntos de la nube')
    C.pct('mujeres_pond_ult', pct(ulj, ulj.sx == 'Mujer', W), 'Mujeres entre los jóvenes de 18-24, ponderado, último año')

    def limpio(o):
        return o.item() if hasattr(o, 'item') else str(o)
    for nombre, obj in (('serie', serie), ('grupos', grupos), ('puntos', puntos), ('texto', C.c)):
        with open(os.path.join(a_.salida, f'{nombre}.json'), 'w', encoding='utf-8') as f:
            json.dump(obj, f, ensure_ascii=False, separators=(',', ':'), default=limpio)
    print('ok:', os.path.normpath(a_.salida), len(semestres), 'semestres,', len(j), 'entrevistas de 18-24,', len(M), 'puntos,', len(C.c), 'cifras')
    print('nube, 2021:', puntos['en_2021'], '· último año:', puntos['en_ultimo'])


if __name__ == '__main__':
    main()
