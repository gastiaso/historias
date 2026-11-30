"""Datos de la historia «La economía» a partir de los microdatos armonizados de Barómetro a barómetro.

Uso:
    python datos/preparar_economia.py RUTA/barometros_armonizados_v2026-10.parquet

Escribe en static/datos/economia/: serie.json, grupos.json, puntos.json y texto.json.
Medida: porcentaje de entrevistados que califican de «buena» o «muy buena» la situación económica (la suya y la de
España), sobre el total de entrevistados del barómetro. Grupos por autoubicación ideológica: izquierda (1-4),
centro (5-6) y derecha (7-10). Ponderación homogénea con nivel de estudios (peso_estudios) en toda la serie, para
poder comparar los años de antes y de después de noviembre de 2023. Margen al 95 % con el intervalo de Wilson sobre
el tamaño efectivo (efecto de diseño de Kish en cada base). «Último año»: los 11 barómetros más recientes.
La nube es una muestra de entrevistas elegida con probabilidad proporcional a esa ponderación, con semilla fija.
Requiere pandas y pyarrow."""
import argparse, json, math, os
import numpy as np, pandas as pd


RUTA = None  # la pone main() con el argumento
T5 = ['Izquierda (1-2)', 'Centro izquierda (3-4)', 'Centro (5-6)', 'Centro derecha (7-8)', 'Derecha (9-10)']
BL = ['izq', 'centro', 'der']
BL_NOMBRE = {'izq': 'Izquierda (1-4)', 'centro': 'Centro (5-6)', 'der': 'Derecha (7-10)', 'sin': 'No se sitúa'}
MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']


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


def pct(df, mask, w='peso_estudios'):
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


def es(x, dec=1):
    return '–' if x is None or (isinstance(x, float) and math.isnan(x)) else f'{x:.{dec}f}'.replace('.', ',')


def miles(n):
    return f'{int(round(n)):,}'.replace(',', '.')


class Cifras:
    """Registro de las cifras que puede citar el guion: tipo ('pct' o None), v, lo, hi, n y, para las que no son
    porcentajes, texto ya escrito. Lo lee src/lib/economia/cifras.js."""

    def __init__(self):
        self.c = {}

    def _pon(self, nombre, d):
        if nombre in self.c:
            raise ValueError(f'cifra repetida: {nombre}')
        self.c[nombre] = d

    def pct(self, nombre, r, que, tipo='pct'):
        self._pon(nombre, {'tipo': tipo, 'v': round(r['v'], 1), 'lo': round(r['lo'], 1), 'hi': round(r['hi'], 1),
                           'n': r['n'], 'que': que})

    def texto(self, nombre, texto, que, v=None):
        self._pon(nombre, {'tipo': None, 'texto': str(texto), 'v': v, 'lo': None, 'hi': None, 'n': None, 'que': que})

    def puntos(self, nombre, valor, que, dec=1, signo=False):
        nulo = round(valor, dec) == 0
        t = es(abs(valor) if (not signo or nulo) else valor, dec)
        if signo and valor > 0 and not nulo:
            t = '+' + t
        self._pon(nombre, {'tipo': None, 'texto': t, 'v': round(valor, 3), 'lo': None, 'hi': None, 'n': None, 'que': que})

W = 'peso_estudios'
ING = ['Menos de 1.100 €', 'De 1.100 a 1.800 €', 'De 1.801 a 2.700 €', 'De 2.701 a 3.900 €', 'De 3.901 a 5.000 €', 'Más de 5.000 €']
EG = ['18-24', '25-34', '35-44', '45-64', '65 y más']
PUNTOS_POR_MES = 320
SEMILLA = 7


def dato(r):
    return {'v': round(r['v'], 1), 'lo': round(r['lo'], 1), 'hi': round(r['hi'], 1), 'n': int(r['n'])}


def main():
    global RUTA
    ap = argparse.ArgumentParser()
    ap.add_argument('parquet')
    ap.add_argument('--salida', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'static', 'datos', 'economia'))
    a_ = ap.parse_args()
    RUTA = a_.parquet
    os.makedirs(a_.salida, exist_ok=True)
    d = cargar(['eco_esp', 'eco_per', 'ingresos_hogar', 'estudios', 'voto_simpatia'])
    e = d[d.eco_esp.notna()].copy()
    for v, c in [('e', 'eco_esp'), ('p', 'eco_per')]:
        s = e[c].astype(str)
        e[v + 'b'] = s.isin(['Muy buena', 'Buena']); e[v + 'm'] = s.isin(['Mala', 'Muy mala']); e[v + 'r'] = s.eq('Regular')
    u = ultimos(d); ult = e[e.mes.isin(u)]; a21 = e[e.anio == '2021']
    C = Cifras()
    C.texto('barometros', len(d.mes.unique()), 'Barómetros de la serie (ene-2021 a oct-2026)')
    C.texto('barometros_economia', len(e.mes.unique()), 'Barómetros que preguntan por la situación económica (falta marzo de 2022)')
    C.texto('entrevistas', miles(len(e)), 'Entrevistas con las preguntas de economía')
    C.texto('primer_mes', mes_largo(e.mes.min()), 'Primer barómetro'); C.texto('ultimo_mes', mes_largo(e.mes.max()), 'Último barómetro')
    C.texto('ult_desde', mes_largo(u[0]), 'Inicio del «último año» (11 barómetros)'); C.texto('ult_hasta', mes_largo(u[-1]), 'Fin del «último año»')
    C.texto('ult_entrevistas', miles(len(ult)), 'Entrevistas del último año')

    def bloque(df, b):
        return df if b == 'total' else df[df.bl == b]
    for per, df in [('21', a21), ('ult', ult)]:
        cuando = 'en 2021' if per == '21' else 'en el último año'
        for b in ['total'] + BL + ['sin']:
            x = bloque(df, b); nb = 'todos' if b == 'total' else BL_NOMBRE[b]
            C.pct(f'esp_{b}_{per}', pct(x, x.eb, W), f'Economía de España buena o muy buena, {nb}, {cuando}')
            C.pct(f'per_{b}_{per}', pct(x, x.pb, W), f'Economía personal buena o muy buena, {nb}, {cuando}')
        C.pct(f'esp_mala_{per}', pct(df, df.em, W), f'Economía de España mala o muy mala, todos, {cuando}')
        C.pct(f'per_mala_{per}', pct(df, df.pm, W), f'Economía personal mala o muy mala, todos, {cuando}')
        for v, nom in [('esp', 'España'), ('per', 'personal')]:
            C.puntos(f'dist_{v}_{per}', C.c[f'{v}_izq_{per}']['v'] - C.c[f'{v}_der_{per}']['v'], f'Distancia izquierda − derecha en «{nom} buena», {cuando} (puntos)')
        C.puntos(f'dist_total_{per}', C.c[f'per_total_{per}']['v'] - C.c[f'esp_total_{per}']['v'], f'Personal buena − España buena, todos, {cuando} (puntos)')
        for b in BL:
            C.puntos(f'dist_propia_{b}_{per}', C.c[f'per_{b}_{per}']['v'] - C.c[f'esp_{b}_{per}']['v'], f'Personal buena − España buena, {BL_NOMBRE[b]}, {cuando} (puntos)')
        for i, t in enumerate(T5, 1):
            x = df[df.ideologia_g.astype(str) == t]
            C.pct(f'esp_t{i}_{per}', pct(x, x.eb, W), f'Economía de España buena, {t}, {cuando}')
            C.pct(f'per_t{i}_{per}', pct(x, x.pb, W), f'Economía personal buena, {t}, {cuando}')
            C.pct(f'peso_t{i}_{per}', pct(d[d.mes.isin(df.mes.unique())], d[d.mes.isin(df.mes.unique())].ideologia_g.astype(str) == t, W), f'Parte de la muestra en {t}, {cuando}')
        dd = d[d.mes.isin(df.mes.unique())]
        C.pct(f'peso_sin_{per}', pct(dd, dd.bl == 'sin', W), f'Parte de la muestra que no se sitúa en la escala, {cuando}')
        # métrica sin «regular»
        for v, nom in [('e', 'esp'), ('p', 'per')]:
            x = df[df[v + 'b'] | df[v + 'm']]
            for b in ['izq', 'der']:
                C.pct(f'sinreg_{nom}_{b}_{per}', pct(x[x.bl == b], x[x.bl == b][v + 'b'], W), f'Buena entre quienes dicen buena o mala ({nom}), {BL_NOMBRE[b]}, {cuando}')
        C.pct(f'regular_per_{per}', pct(df, df.pr, W), f'«Regular» (no leída) en la economía personal, {cuando}')
        C.pct(f'regular_esp_{per}', pct(df, df.er, W), f'«Regular» (no leída) en la economía de España, {cuando}')
    m0 = e[e.mes == e.mes.min()]
    for b in ['izq', 'der']:
        C.pct(f'esp_{b}_ini', pct(m0[m0.bl == b], m0[m0.bl == b].eb, W), f'Economía de España buena, {BL_NOMBRE[b]}, enero de 2021')
    C.puntos('dist_esp_ini', C.c['esp_izq_ini']['v'] - C.c['esp_der_ini']['v'], 'Distancia izquierda − derecha en «España buena», enero de 2021')
    # distancia año a año
    anual = []
    for a, g in e.groupby('anio'):
        r = {b: pct(g[g.bl == b], g[g.bl == b].eb, W) for b in BL}; p = {b: pct(g[g.bl == b], g[g.bl == b].pb, W) for b in BL}
        C.puntos(f'dist_esp_{a}', r['izq']['v'] - r['der']['v'], f'Distancia izquierda − derecha en «España buena», {a}')
        anual.append({'anio': a, **{f'esp_{b}': round(r[b]['v'], 1) for b in BL}, **{f'per_{b}': round(p[b]['v'], 1) for b in BL},
                      'dist_esp': round(r['izq']['v'] - r['der']['v'], 1), 'dist_per': round(p['izq']['v'] - p['der']['v'], 1),
                      **{f'n_{b}': r[b]['n'] for b in BL}})
    # ingresos (último año, peso del CIS = peso_estudios desde nov-2023)
    ing = []
    for i, t in enumerate(ING, 1):
        s = ult[ult.ingresos_hogar.astype(str) == t]
        for b in BL:
            x = s[s.bl == b]; a = pct(x, x.eb, W); c = pct(x, x.pb, W)
            C.pct(f'esp_{b}_ing{i}', a, f'Economía de España buena, {BL_NOMBRE[b]}, hogares de «{t}», último año')
            C.pct(f'per_{b}_ing{i}', c, f'Economía personal buena, {BL_NOMBRE[b]}, hogares de «{t}», último año')
            ing.append({'ingresos': t, 'bloque': b, 'esp': round(a['v'], 1), 'esp_lo': round(a['lo'], 1), 'esp_hi': round(a['hi'], 1),
                        'per': round(c['v'], 1), 'per_lo': round(c['lo'], 1), 'per_hi': round(c['hi'], 1), 'n': a['n']})
    for b in BL:
        vals = [C.c[f'esp_{b}_ing{i}']['v'] for i in range(1, 7)]
        C.texto(f'esp_{b}_ing_min', es(min(vals), 0) + ' %', f'Mínimo de «España buena» entre los seis tramos de ingresos, {BL_NOMBRE[b]}', min(vals))
        C.texto(f'esp_{b}_ing_max', es(max(vals), 0) + ' %', f'Máximo de «España buena» entre los seis tramos de ingresos, {BL_NOMBRE[b]}', max(vals))
    for v_, nom_ in [('esp', 'España'), ('per', 'personal')]:
        difs = [C.c[f'{v_}_izq_ing{i}']['v'] - C.c[f'{v_}_der_ing{i}']['v'] for i in range(1, 7)]
        C.puntos(f'dif_{v_}_ing_min', min(difs), f'Menor distancia izquierda − derecha en «{nom_} buena» entre los seis tramos de ingresos (puntos)', 0)
        C.puntos(f'dif_{v_}_ing_max', max(difs), f'Mayor distancia izquierda − derecha en «{nom_} buena» entre los seis tramos de ingresos (puntos)', 0)
    assert round(C.c['sinreg_per_der_21']['v']) == round(C.c['sinreg_per_der_ult']['v'])
    C.texto('n_ingresos_min', miles(min(x_['n'] for x_ in ing)), 'Entrevistas en la celda más pequeña del cruce de ingresos por bloque', int(min(x_['n'] for x_ in ing)))
    C.pct('sin_ingresos', pct(ult, ~ult.ingresos_hogar.astype(str).isin(ING), W), 'Sin dato de ingresos del hogar (NS/NC), último año')
    # edad y sexo (último año)
    edad = []
    for g_ in EG:
        s = ult[ult.eg == g_]; k = g_.replace(' y más', '_mas').replace('-', '_')
        for b in ['izq', 'der']:
            x = s[s.bl == b]; a = pct(x, x.eb, W); c = pct(x, x.pb, W)
            C.pct(f'esp_{b}_{k}', a, f'Economía de España buena, {BL_NOMBRE[b]}, {g_} años, último año')
            C.pct(f'per_{b}_{k}', c, f'Economía personal buena, {BL_NOMBRE[b]}, {g_} años, último año')
            edad.append({'edad': g_, 'bloque': b, 'esp': round(a['v'], 1), 'esp_lo': round(a['lo'], 1), 'esp_hi': round(a['hi'], 1), 'per': round(c['v'], 1), 'n': a['n']})
        C.puntos(f'dist_esp_{k}', C.c[f'esp_izq_{k}']['v'] - C.c[f'esp_der_{k}']['v'], f'Distancia izquierda − derecha en «España buena», {g_} años, último año')
    for sx, k in [('Hombre', 'hombres'), ('Mujer', 'mujeres')]:
        s = ult[ult.sexo.astype(str) == sx]
        for b in ['izq', 'der']:
            x = s[s.bl == b]; C.pct(f'esp_{b}_{k}', pct(x, x.eb, W), f'Economía de España buena, {BL_NOMBRE[b]}, {k}, último año')
    # comprobaciones: orden de las preguntas (nov-2022), peso del CIS, estudios y voto + simpatía
    for m_ in ['2022-10', '2022-11']:
        g = e[e.mes == m_]; k = m_.replace('-', '_')
        C.pct(f'esp_total_{k}', pct(g, g.eb, W), f'Economía de España buena, todos, {mes_largo(m_)}'); C.pct(f'per_total_{k}', pct(g, g.pb, W), f'Economía personal buena, todos, {mes_largo(m_)}')
    C.pct('per_total_21_cis', pct(a21, a21.pb, 'peso'), 'Economía personal buena, todos, en 2021, con el peso del CIS (sin ajuste por estudios)')
    C.pct('esp_total_21_cis', pct(a21, a21.eb, 'peso'), 'Economía de España buena, todos, en 2021, con el peso del CIS')
    dd = ult
    dist_est = {}
    for niv in ['Primaria', 'Secundaria 1ª etapa', 'Secundaria 2ª etapa', 'F.P.', 'Superiores']:
        x = dd[dd.estudios.astype(str) == niv]
        dist_est[niv] = pct(x[x.bl == 'izq'], x[x.bl == 'izq'].eb, W)['v'] - pct(x[x.bl == 'der'], x[x.bl == 'der'].eb, W)['v']
    C.puntos('dist_esp_estudios_min', min(dist_est.values()), f'Menor distancia izquierda − derecha en «España buena» por nivel de estudios ({min(dist_est, key=dist_est.get)}), último año')
    C.puntos('dist_esp_estudios_max', max(dist_est.values()), f'Mayor distancia por nivel de estudios ({max(dist_est, key=dist_est.get)}), último año')
    for p_ in ['PSOE', 'PP', 'VOX']:
        x = dd[dd.voto_simpatia.astype(str) == p_]; C.pct(f'esp_{p_.lower()}_ult', pct(x, x.eb, W), f'Economía de España buena entre quienes votarían o simpatizan con {p_}, último año')
    C.puntos('dist_esp_hombres', C.c['esp_izq_hombres']['v'] - C.c['esp_der_hombres']['v'], 'Distancia izquierda − derecha en «España buena», hombres, último año')
    C.puntos('dist_esp_mujeres', C.c['esp_izq_mujeres']['v'] - C.c['esp_der_mujeres']['v'], 'Distancia izquierda − derecha en «España buena», mujeres, último año')
    C.puntos('sinreg_dist_esp_21', C.c['sinreg_esp_izq_21']['v'] - C.c['sinreg_esp_der_21']['v'], 'Distancia izquierda − derecha en España, métrica sin «regular», 2021')
    C.puntos('sinreg_dist_esp_ult', C.c['sinreg_esp_izq_ult']['v'] - C.c['sinreg_esp_der_ult']['v'], 'Distancia izquierda − derecha en España, métrica sin «regular», último año')

    # ---- serie.json: mes a mes, todos y los tres bloques (null en los barómetros sin las preguntas)
    meses = sorted(d.mes.unique())
    con = set(e.mes.unique())

    def mensual(b, col):
        out = {'v': [], 'lo': [], 'hi': []}
        for m_ in meses:
            if m_ not in con:
                for k in out: out[k].append(None)
                continue
            x = bloque(e[e.mes == m_], b); r = pct(x, x[col], W)
            for k in out: out[k].append(round(r[k], 1))
        return out
    serie = {
        'meses': meses, 'sin_pregunta': [m_ for m_ in meses if m_ not in con],
        'n': [int((e.mes == m_).sum()) for m_ in meses],
        'total': {'esp': mensual('total', 'eb'), 'per': mensual('total', 'pb')},
        'bloques': {b: {'esp': mensual(b, 'eb'), 'per': mensual(b, 'pb'), 'n': [int(((e.mes == m_) & (e.bl == b)).sum()) for m_ in meses]} for b in BL},
        'ultimo': {'desde': u[0], 'hasta': u[-1],
                   **{b: {'esp': dato(pct(bloque(ult, b), bloque(ult, b).eb, W)), 'per': dato(pct(bloque(ult, b), bloque(ult, b).pb, W))} for b in ['total'] + BL}},
        'edicion': {'estudios': len(meses), 'con_pregunta': len(con), 'entrevistas': int(len(e)), 'desde': meses[0], 'hasta': meses[-1]},
    }

    # ---- grupos.json: los gráficos de filas
    def par(x):
        return {'esp': dato(pct(x, x.eb, W)), 'per': dato(pct(x, x.pb, W))}
    grupos = {
        'ventana': {'desde': u[0], 'hasta': u[-1]},
        'paradoja': [{'b': b, 'cuando': per, **par(bloque(df, b))} for b in BL for per, df in [('2021', a21), ('ultimo', ult)]],
        'ingresos': [{'g': t, **{b: par(ult[(ult.ingresos_hogar.astype(str) == t) & (ult.bl == b)]) for b in BL}} for t in ING],
        'edad': [{'g': g_, **{b: par(ult[(ult.eg == g_) & (ult.bl == b)]) for b in BL}} for g_ in EG],
        'anual': anual,
    }
    for fila in grupos['ingresos'] + grupos['edad']:
        for b in BL:
            assert fila[b]['esp']['n'] >= 50, (fila['g'], b)

    # ---- puntos.json: muestra con probabilidad proporcional al peso, igualada por mes, semilla fija
    rng = np.random.default_rng(SEMILLA)
    filas = []
    for m_ in meses:
        g = e[e.mes == m_]
        if not len(g):
            continue
        p = g[W].to_numpy(float); p = p / p.sum()
        filas.append(g.iloc[rng.choice(len(g), size=min(PUNTOS_POR_MES, len(g)), replace=False, p=p)])
    M = pd.concat(filas); M = M.iloc[rng.permutation(len(M))]
    im = {m_: k for k, m_ in enumerate(meses)}
    Mu = M[M.mes.isin(u)]
    puntos = {
        'n': int(len(M)), 'por_mes': PUNTOS_POR_MES, 'semilla': SEMILLA, 'ponderado': True,
        'mes': [im[m_] for m_ in M.mes], 'dia': [int(x) for x in rng.integers(0, 100, len(M))],
        'ult': [int(x) for x in M.mes.isin(u)], 'per': [int(x) for x in M.pb], 'esp': [int(x) for x in M.eb],
        'en_ultimo': {'n': int(len(Mu)), 'per': round(100 * float(Mu.pb.mean()), 1), 'esp': round(100 * float(Mu.eb.mean()), 1)},
    }
    # La nube tiene que parecerse a las cifras del texto: si se aleja más de dos puntos, algo va mal.
    for k_, c_ in (('per', 'per_total_ult'), ('esp', 'esp_total_ult')):
        assert abs(puntos['en_ultimo'][k_] - C.c[c_]['v']) <= 2, (k_, puntos['en_ultimo'][k_], C.c[c_]['v'])
    C.texto('puntos_por_barometro', PUNTOS_POR_MES, 'Puntos de la nube por barómetro')
    C.texto('puntos', miles(len(M)), 'Puntos de la nube')

    def limpio(o):
        return o.item() if hasattr(o, 'item') else str(o)
    for nombre, obj in (('serie', serie), ('grupos', grupos), ('puntos', puntos), ('texto', C.c)):
        with open(os.path.join(a_.salida, f'{nombre}.json'), 'w', encoding='utf-8') as f:
            json.dump(obj, f, ensure_ascii=False, separators=(',', ':'), default=limpio)
    print('ok:', os.path.normpath(a_.salida), len(con), 'barómetros,', len(e), 'entrevistas,', len(M), 'puntos,', len(C.c), 'cifras')
    print('nube, último año:', puntos['en_ultimo'], '· texto:', C.c['per_total_ult']['v'], C.c['esp_total_ult']['v'])


if __name__ == '__main__':
    main()
