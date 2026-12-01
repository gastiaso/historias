// Las cifras que el guion de la economía puede citar por su nombre. Vienen ya calculadas en
// static/datos/economia/texto.json (datos/preparar_economia.py); aquí solo se les pone el color de su medida.
// Con «npm run dev» se ven todas al pie de la historia.

/**
 * 'esp' y 'per' son porcentajes de «buena o muy buena» (economía de España y personal), que salen en su color;
 * 'pct' es otro porcentaje, sin color; null es una cifra que ya viene escrita.
 * @returns {Record<string, import('$lib/vivienda/cifras.js').Cifra>}
 */
export function cifrasEconomia(texto) {
	/** @type {Record<string, import('$lib/vivienda/cifras.js').Cifra>} */
	const c = {};
	for (const [nombre, d] of Object.entries(texto)) {
		const { que, ...resto } = d;
		let tipo = d.tipo;
		if (tipo === 'pct' && /^(sinreg_)?esp_/.test(nombre)) tipo = 'esp';
		else if (tipo === 'pct' && /^(sinreg_)?per_/.test(nombre)) tipo = 'per';
		c[nombre] = { ...resto, tipo, nota: que };
	}
	return c;
}
