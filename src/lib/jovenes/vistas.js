// Qué dibuja cada estado del gráfico de jóvenes: capa, líneas, filas y notas. Solo arma los datos; el dibujo está
// en Lineas.svelte, Barras.svelte y Filas.svelte (y la nube, en Nube.svelte).
//
// Hombres y mujeres no llevan color propio: se distinguen por la forma de la marca (punto lleno, ellos; anillo,
// ellas) y por su rótulo. La distancia entre los dos va en teja. Lo que no es ideología (la religión) va en azul.

import { decimal, entero, mes, porcentaje } from '$lib/formato.js';

export const CAPA = {
	nube: 'nube',
	'nube-sexo': 'nube',
	serie: 'lineas',
	abuelos: 'lineas',
	veinte: 'lineas',
	'abuelos-veinte': 'lineas',
	'religion-veinte': 'lineas',
	religion: 'lineas',
	'religion-sexo': 'lineas',
	'letra-pequena': 'lineas',
	cierre: 'lineas',
	bloques: 'barras',
	edades: 'filas',
	generaciones: 'filas',
	'religion-ideologia': 'filas'
};

export const esReligion = (estado) => estado.startsWith('religion');

/** Los estados de la serie larga (2006-2026), que leen larga.json. */
export const LARGOS = new Set(['veinte', 'abuelos-veinte', 'religion-veinte']);

/** Escala ideológica en los gráficos de medias: de 3,5 a 6, con la referencia marcada (la media de todos los
    entrevistados, de cualquier edad, en el último año: serie.pais). */
const escala = (referencia) => ({ dominio: [3.5, 6], ticks: [4, 5, 6], formato: (v) => decimal(v, 0), referencia });

const conMargen = (v, lo, hi) => `${decimal(v, 2)} (${decimal(lo, 2)}–${decimal(hi, 2)})`;
const pctMargen = (d) => `${porcentaje(d.v)} (${decimal(d.lo)}–${porcentaje(d.hi)})`;
const semestre = (s) => `${s.endsWith('S1') ? 'Primer' : 'Segundo'} semestre de ${s.slice(0, 4)}`;
/** Fechas de campo de una encuesta: «Del 7 al 30 de octubre de 2026». */
function campo(p) {
	const [d0, d1] = [Number(p.desde.slice(8)), Number(p.hasta.slice(8))];
	if (p.desde.slice(0, 7) === p.hasta.slice(0, 7)) return `Del ${d0} al ${d1} de ${mes(p.hasta.slice(0, 7))}`;
	return `Del ${d0} de ${mes(p.desde.slice(0, 7))} al ${d1} de ${mes(p.hasta.slice(0, 7))}`;
}
const columna = (d) => ({ v: d.map((x) => x.v), lo: d.map((x) => x.lo), hi: d.map((x) => x.hi), n: d.map((x) => x.n) });

/** Etiquetas del eje de los semestres: el año, centrado entre sus dos semestres. */
function años(semestres) {
	const out = [];
	semestres.forEach((s, i) => {
		const a = s.slice(0, 4);
		const previo = out[out.length - 1];
		if (previo?.t === a) previo.pos = (previo.desde + i) / 2;
		else out.push({ t: a, pos: i, desde: i });
	});
	return out;
}

/** Las líneas: semestres (serie, abuelos y los pasos de texto), años (religión) o la serie larga. */
export function vistaLineas(estado, serie, grupos, r, larga) {
	if (LARGOS.has(estado)) return veinteAnios(estado, larga, r);
	if (esReligion(estado)) return religion(estado === 'religion-sexo', grupos, r);
	return semestral(estado === 'abuelos', serie, r);
}

function semestral(abuelos, s, r) {
	const N = s.semestres.length;
	// El último semestre se dibuja discontinuo si tiene menos barómetros que los demás.
	const corto = s.barometros[N - 1] < Math.min(...s.barometros.slice(0, -1));
	const J = s.jovenes;
	const final = (d) => ({ v: d.v, t: decimal(d.v) });
	const A = { id: 'h', ...J.h, forma: 'lleno', clase: 'tinta', banda: true, nombre: abuelos ? r.hombres_jovenes : r.hombres, final: final(s.ultimo.h) };
	const B = abuelos
		? { id: 'h65', ...s.mayores_h, forma: 'cuadro', clase: 'tinta', banda: true, nombre: r.hombres_mayores, final: final(s.ultimo.h65) }
		: { id: 'm', ...J.m, forma: 'anillo', clase: 'tinta', banda: true, nombre: r.mujeres, final: final(s.ultimo.m) };
	const i0 = s.semestres.indexOf(s.metodo.antes);
	// Contraste (solo con hombres y mujeres de 18 a 24): los dos preelectorales del CIS, en rombos, junto al
	// semestre en el que se hicieron. No forman parte de la línea.
	const extras = abuelos
		? []
		: s.preelectorales.map((p) => {
				const g = [
					`${p.nombre} (CIS, estudio ${p.estudio}), con su propia ponderación`,
					`${campo(p)} · ${entero(p.entrevistas)} entrevistas`,
					`${r.hombres}: ${conMargen(p.h.v, p.h.lo, p.h.hi)} · ${entero(p.h.n)} entrevistas`,
					`${r.mujeres}: ${conMargen(p.m.v, p.m.lo, p.m.hi)} · ${entero(p.m.n)} entrevistas`,
					`${r.distancia}: ${decimal(p.brecha.v, 2)} ±${decimal(p.brecha.pm, 2)}`
				].join('\n');
				return { pos: s.semestres.indexOf(p.semestre) + 0.26, marcas: [{ v: p.h.v, lleno: true, g }, { v: p.m.v, lleno: false, g }] };
			});
	return {
		id: abuelos ? 'abuelos' : 'serie',
		x: s.semestres,
		etiquetasX: años(s.semestres),
		...escala(s.pais.ultimo.v),
		ejes: { arriba: r.mas_derecha, abajo: r.mas_izquierda },
		lineas: [A, B],
		extras,
		distancia: ['h', abuelos ? 'h65' : 'm'],
		leyenda: [
			{ forma: 'distancia', t: r.distancia },
			{ forma: 'referencia', t: r.media_pais },
			...(extras.length ? [{ forma: 'preelectoral', t: r.preelectoral }] : [])
		],
		discontinuoDesde: corto ? N - 2 : null,
		metodo: i0 >= 0 ? { entre: i0 } : null,
		notas: [
			{ icono: 'aviso', t: r.metodo },
			...(corto ? [{ icono: 'discontinuo', t: r.ultimo_semestre }] : []),
			{ icono: null, t: `${r.media_final}. ${r.ultimo}` }
		],
		globo: (i) => {
			const fila = (l) => `${l.nombre}: ${conMargen(l.v[i], l.lo[i], l.hi[i])} · ${entero(l.n[i])} entrevistas`;
			const lineas = [`${semestre(s.semestres[i])} · ${s.barometros[i]} barómetros`, fila(A), fila(B)];
			if (!abuelos) lineas.push(`${r.distancia}: ${conMargen(J.brecha.v[i], J.brecha.lo[i], J.brecha.hi[i])}`);
			return lineas.join('\n');
		}
	};
}

function religion(porSexo, g, r) {
	const R = g.religion;
	const ultimo = (d) => ({ v: d[d.length - 1].v, t: porcentaje(d[d.length - 1].v, 0) });
	const lineas = porSexo
		? [
				{ id: 'h', ...columna(R.jovenes.h), forma: 'lleno', clase: 'azul', banda: true, nombre: r.hombres, final: ultimo(R.jovenes.h) },
				{ id: 'm', ...columna(R.jovenes.m), forma: 'anillo', clase: 'azul', banda: true, nombre: r.mujeres, final: ultimo(R.jovenes.m) }
			]
		: Object.entries(R.edades).map(([e, d], k) => ({
				id: e,
				...columna(d),
				forma: k === 0 ? 'lleno' : null,
				clase: k === 0 ? 'azul' : 'gris',
				banda: k === 0,
				nombre: e,
				final: ultimo(d)
			}));
	return {
		id: porSexo ? 'religion-sexo' : 'religion',
		x: R.anios,
		etiquetasX: R.anios.map((t, i) => ({ t, pos: i })),
		dominio: [20, 80],
		ticks: [20, 40, 60, 80],
		formato: (v) => decimal(v, 0),
		unidad: ' %',
		referencia: null,
		ejes: null,
		titulo: porSexo ? r.catolicos_jovenes : r.catolicos,
		lineas,
		distancia: null,
		leyenda: [],
		discontinuoDesde: null,
		metodo: null,
		notas: [{ icono: null, t: r.anio_parcial }],
		globo: (i) =>
			[R.anios[i], r.catolicos, ...lineas.map((l) => `${l.nombre}: ${pctMargen({ v: l.v[i], lo: l.lo[i], hi: l.hi[i] })} · ${entero(l.n[i])} entrevistas`)].join('\n')
	};
}

/** Qué periodo es cada punto de la serie larga: un año, o el tramo que lo sustituye en el cambio de modo. */
function periodo(p) {
	const año = p.desde.slice(0, 4) === p.hasta.slice(0, 4) && p.desde.endsWith('-01') && p.hasta.endsWith('-12');
	const cuando = año ? p.p : `De ${mes(p.desde)} a ${mes(p.hasta)}`;
	const modo = p.telefono ? 'por teléfono' : p.tableta ? 'en persona (en papel y con tableta)' : 'en persona';
	return `${cuando} · ${p.barometros} barómetros · ${modo}`;
}

/** La serie larga, de 2006 a hoy: hombres y mujeres de 18 a 24 años («veinte»), hombres jóvenes y mayores
    («abuelos-veinte») o católicos de 18 a 24 años («religion-veinte»). Años naturales, salvo en el cambio de la
    entrevista en persona al teléfono (abril de 2020), que se marca y donde las líneas se cortan. */
function veinteAnios(estado, L, r) {
	const P = L.periodos;
	const salto = P.findIndex((p) => p.telefono) - 1; // último periodo en persona
	const religion = estado === 'religion-veinte';
	const abuelos = estado === 'abuelos-veinte';
	const ultimo = (d, f) => ({ v: d[d.length - 1].v, t: f(d[d.length - 1].v) });
	const pc = (v) => porcentaje(v, 0);
	const lineas = religion
		? [
				{ id: 'h', ...columna(L.catolicos.h), forma: 'lleno', clase: 'azul', banda: true, nombre: r.hombres, final: ultimo(L.catolicos.h, pc) },
				{ id: 'm', ...columna(L.catolicos.m), forma: 'anillo', clase: 'azul', banda: true, nombre: r.mujeres, final: ultimo(L.catolicos.m, pc) }
			]
		: [
				{ id: 'h', ...columna(L.jovenes.h), forma: 'lleno', clase: 'tinta', banda: true, nombre: abuelos ? r.hombres_jovenes : r.hombres, final: ultimo(L.jovenes.h, decimal) },
				abuelos
					? { id: 'h65', ...columna(L.mayores_h), forma: 'cuadro', clase: 'tinta', banda: true, nombre: r.hombres_mayores, final: ultimo(L.mayores_h, decimal) }
					: { id: 'm', ...columna(L.jovenes.m), forma: 'anillo', clase: 'tinta', banda: true, nombre: r.mujeres, final: ultimo(L.jovenes.m, decimal) }
			];
	const dist = abuelos ? L.nietos_abuelos : L.jovenes.brecha;
	// En el eje, un año de cada cuatro: veintiún puntos no caben rotulados en el móvil.
	const rotulados = new Set(['2006', '2010', '2014', '2018', '2022', '2026']);
	return {
		id: estado,
		x: P.map((p) => p.p),
		etiquetasX: P.map((p, i) => ({ t: p.p, pos: i })).filter((k) => rotulados.has(k.t)),
		...(religion
			? { dominio: [20, 80], ticks: [20, 40, 60, 80], formato: (v) => decimal(v, 0), unidad: ' %', referencia: null, ejes: null, titulo: r.catolicos_jovenes }
			: { ...escala(null), ejes: { arriba: r.mas_derecha, abajo: r.mas_izquierda } }),
		lineas,
		extras: [],
		distancia: religion ? null : ['h', abuelos ? 'h65' : 'm'],
		leyenda: religion ? [] : [{ forma: 'distancia', t: r.distancia }],
		discontinuoDesde: null,
		metodo: { entre: salto },
		salto,
		notas: [
			{ icono: 'aviso', t: r.modo },
			{ icono: null, t: r.periodos_largos }
		],
		globo: (i) => {
			const fila = (l) =>
				religion
					? `${l.nombre}: ${pctMargen({ v: l.v[i], lo: l.lo[i], hi: l.hi[i] })} · ${entero(l.n[i])} entrevistas`
					: `${l.nombre}: ${conMargen(l.v[i], l.lo[i], l.hi[i])} · ${entero(l.n[i])} entrevistas`;
			const out = [periodo(P[i]), ...(religion ? [r.catolicos] : []), ...lineas.map(fila)];
			if (!religion) out.push(`${r.distancia}: ${conMargen(dist[i].v, dist[i].lo, dist[i].hi)}`);
			return out.join('\n');
		}
	};
}

/** Filas con dos marcas unidas por un tramo: edades, generaciones y católicos por bloque ideológico. */
export function vistaFilas(estado, grupos, r, referencia) {
	if (estado === 'religion-ideologia') return religionIdeologia(grupos, r);
	const generaciones = estado === 'generaciones';
	const lista = generaciones ? grupos.generaciones : grupos.edades;
	const filas = [];
	lista.forEach((e, k) => {
		const titulo = generaciones ? e.g : `${e.g} años`;
		for (const cuando of ['2021', 'ultimo']) {
			const par = e[cuando];
			const edad = generaciones ? e[cuando === '2021' ? 'edad_2021' : 'edad_ultimo'] : null;
			const sub = (cuando === '2021' ? r.anio2021 : r.ultimo_corto) + (edad ? ` · ${edad[0] === edad[1] ? edad[0] : `${edad[0]}-${edad[1]}`}` : '');
			// La generación más joven solo tenía 18 años en 2021 (un año de nacimiento): no se compara.
			const sinComparar = !par || (edad && edad[0] === edad[1]);
			const globo = par
				? [`${titulo}, ${sub.toLowerCase()}`, `${r.hombres}: ${conMargen(par.h.v, par.h.lo, par.h.hi)} · ${entero(par.h.n)} entrevistas`,
					`${r.mujeres}: ${conMargen(par.m.v, par.m.lo, par.m.hi)} · ${entero(par.m.n)} entrevistas`,
					`${r.distancia}: ${decimal(Math.abs(par.brecha.v), 2)} ±${decimal(par.brecha.pm, 2)}`].join('\n')
				: '';
			filas.push({
				titulo: cuando === '2021' ? titulo : '',
				sub,
				separa: cuando === '2021' && k > 0,
				tenue: cuando === '2021',
				aviso: sinComparar ? r.generacion_sin_2021 : null,
				marcas: sinComparar
					? []
					: [
							{ forma: 'anillo', clase: 'tinta', v: par.m.v, g: globo },
							{ forma: 'lleno', clase: 'tinta', v: par.h.v, g: globo }
						],
				union: sinComparar ? null : { clase: 'distancia', t: decimal(Math.abs(par.brecha.v)) }
			});
		}
	});
	return {
		id: estado,
		...escala(referencia),
		unidad: '',
		eje: r.escala,
		leyenda: [
			{ forma: 'lleno', clase: 'tinta', t: r.hombres },
			{ forma: 'anillo', clase: 'tinta', t: r.mujeres },
			{ forma: 'distancia', t: r.distancia },
			{ forma: 'referencia', t: r.media_pais }
		],
		filas,
		notas: [generaciones ? `${r.generaciones}. ${r.ultimo}` : r.ultimo]
	};
}

function religionIdeologia(grupos, r) {
	const RI = grupos.religion_ideologia;
	const NOMBRE = { izq: r.izquierda, centro: r.centro, der: r.derecha };
	const [pi, pf] = [r.periodo_ini, r.periodo_fin];
	return {
		id: 'religion-ideologia',
		dominio: [0, 80],
		ticks: [0, 20, 40, 60, 80],
		formato: (v) => decimal(v, 0),
		unidad: ' %',
		referencia: null,
		eje: null,
		leyenda: [{ forma: 'anillo', clase: 'azul', t: pi }, { forma: 'lleno', clase: 'azul', t: pf }],
		filas: RI.h.map((b, k) => {
			const g = [`${r.hombres_jovenes}, ${NOMBRE[b.b]}`, r.catolicos, `${pi}: ${pctMargen(b.ini)} · ${entero(b.ini.n)} entrevistas`,
				`${pf}: ${pctMargen(b.fin)} · ${entero(b.fin.n)} entrevistas`].join('\n');
			const cambio = b.fin.v - b.ini.v;
			return {
				titulo: NOMBRE[b.b],
				sub: `${porcentaje(b.peso_ini, 0)} → ${porcentaje(b.peso_fin, 0)}`,
				separa: k > 0,
				tenue: false,
				aviso: null,
				marcas: [
					{ forma: 'anillo', clase: 'azul', v: b.ini.v, g },
					{ forma: 'lleno', clase: 'azul', v: b.fin.v, g }
				],
				union: { clase: 'cambio', t: `${cambio >= 0.5 ? '+' : cambio <= -0.5 ? '−' : ''}${decimal(Math.abs(cambio), 0)}` }
			};
		}),
		notas: [`${r.hombres_jovenes}. ${r.catolicos}. ${r.reparto}`]
	};
}
