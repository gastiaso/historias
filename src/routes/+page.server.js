// La portada lee el título y la entradilla de cada historia de su guion: no hay que copiarlos a mano.
import { cargarVivienda } from '$lib/vivienda/cargar.js';
import { cargarEconomia } from '$lib/economia/cargar.js';
import { cargarJovenes } from '$lib/jovenes/cargar.js';
import { aTexto } from '$lib/guion.js';

export function load() {
	const { guion, lineaEdicion } = cargarVivienda();
	const economia = cargarEconomia();
	const jovenes = cargarJovenes();
	return {
		// La más reciente, primero.
		historias: [
			{
				ruta: 'jovenes/',
				titulo: aTexto(jovenes.guion.cabecera.titulo),
				entradilla: aTexto(jovenes.guion.cabecera.entradilla),
				edicion: jovenes.lineaEdicion
			},
			{
				ruta: 'economia/',
				titulo: aTexto(economia.guion.cabecera.titulo),
				entradilla: aTexto(economia.guion.cabecera.entradilla),
				edicion: economia.lineaEdicion
			},
			{
				ruta: 'vivienda/',
				titulo: aTexto(guion.cabecera.titulo),
				entradilla: aTexto(guion.cabecera.entradilla),
				edicion: lineaEdicion
			}
		]
	};
}
