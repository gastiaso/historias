// Arma la historia de la economía: guion + cifras de los JSON. Lo usan la propia historia y la portada del sitio.
import { error } from '@sveltejs/kit';
import { dev } from '$app/environment';
import fuente from '$guiones/economia.md?raw';
import serie from '$datos/economia/serie.json';
import grupos from '$datos/economia/grupos.json';
import texto from '$datos/economia/texto.json';
import { leerGuion } from '$lib/guion.js';
import { cifrasEconomia } from './cifras.js';
import { ESTADOS, ROTULOS } from './estados.js';
import { mes } from '$lib/formato.js';

export function cargarEconomia() {
	try {
		const cifras = cifrasEconomia(texto);
		const guion = leerGuion(fuente, cifras, ESTADOS, ROTULOS);
		const E = serie.edicion;
		return { cifras, guion, serie, grupos, lineaEdicion: `Datos de ${mes(E.desde)} a ${mes(E.hasta)}` };
	} catch (e) {
		// Al escribir, el fallo se ve en la propia página; al construir, para la construcción con el mismo mensaje.
		if (dev) error(500, e.message);
		throw e;
	}
}
