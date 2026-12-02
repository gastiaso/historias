// Arma la historia de jóvenes: guion + cifras de los JSON. Lo usan la propia historia y la portada del sitio.
import { error } from '@sveltejs/kit';
import { dev } from '$app/environment';
import fuente from '$guiones/jovenes.md?raw';
import serie from '$datos/jovenes/serie.json';
import grupos from '$datos/jovenes/grupos.json';
import texto from '$datos/jovenes/texto.json';
import { leerGuion } from '$lib/guion.js';
import { cifrasJovenes } from './cifras.js';
import { ESTADOS, ROTULOS } from './estados.js';
import { mes } from '$lib/formato.js';

export function cargarJovenes() {
	try {
		const cifras = cifrasJovenes(texto);
		const guion = leerGuion(fuente, cifras, ESTADOS, ROTULOS);
		const E = serie.edicion;
		return { cifras, guion, serie, grupos, lineaEdicion: `Datos de ${mes(E.desde)} a ${mes(E.hasta)}` };
	} catch (e) {
		// Al escribir, el fallo se ve en la propia página; al construir, para la construcción con el mismo mensaje.
		if (dev) error(500, e.message);
		throw e;
	}
}
