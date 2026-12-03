// Las cifras que el guion de jóvenes puede citar por su nombre. Vienen ya calculadas en
// static/datos/jovenes/texto.json (datos/preparar_jovenes.py); aquí solo se decide cómo se escriben.
// Con «npm run dev» se ven todas al pie de la historia.
//
// - Porcentajes ('pct'): como en las otras historias, con su margen en el globo.
// - Medias y distancias en la escala ideológica (1 a 10): con un decimal; con «:2», con dos. El globo da el
//   margen con dos decimales y, si lo hay, el número de entrevistas.
// - Las distancias entre hombres y mujeres (y entre nietos y abuelos) salen en teja, como en los gráficos.

import { decimal, entero } from '$lib/formato.js';

const DISTANCIA = /^(brecha_(?!mg_|sp_|hom_|cis_|aut_)|meseta_(min|max)$|nietos_abuelos_abs_|l_(brecha|nietos|nietas)_)/;

/** Margen con dos decimales: 4.659 → «4,66». */
const dosDecimales = (v) => decimal(v, 2);
/** El signo menos tipográfico. */
const menos = (t) => t.replace(/^-/, '−');

/** @returns {Record<string, import('$lib/vivienda/cifras.js').Cifra>} */
export function cifrasJovenes(texto) {
	/** @type {Record<string, import('$lib/vivienda/cifras.js').Cifra>} */
	const c = {};
	for (const [nombre, d] of Object.entries(texto)) {
		const nota = d.que;
		if (d.tipo === 'pct') {
			c[nombre] = { tipo: 'pct', v: d.v, lo: d.lo, hi: d.hi, n: d.n, nota };
			continue;
		}
		if (!d.escala || !d.uno) {
			// Los porcentajes ya escritos (los contrafactuales) traen un espacio normal antes de «%»: que no se parta.
			c[nombre] = { tipo: null, texto: d.texto.replace(/ %/g, ' %'), nota };
			continue;
		}
		// texto.json ya trae las dos formas: «uno» (un decimal) y «texto» (dos). Las distancias sin signo vienen en
		// valor absoluto (la de los mayores de 65 va al revés).
		let margen = '';
		if (d.lo != null && d.hi != null) margen = `${dosDecimales(d.lo)}–${dosDecimales(d.hi)}`;
		else if (d.ic) margen = `${dosDecimales(d.ic[0])}–${dosDecimales(d.ic[1])}`;
		else if (d.pm != null) margen = `±${dosDecimales(d.pm)}`;
		const n = d.n ?? d.nm;
		c[nombre] = {
			tipo: null,
			texto: menos(d.uno),
			dos: menos(d.texto),
			margen: margen ? `Margen de error al 95 %: ${margen}${n ? `. ${entero(n)} entrevistas` : ''}` : '',
			clase: DISTANCIA.test(nombre) ? 'cifra distancia' : 'cifra',
			nota
		};
	}
	return c;
}
