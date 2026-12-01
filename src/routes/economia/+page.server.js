// La historia se arma al construir el sitio (ver $lib/economia/cargar.js). El navegador recibe el texto ya escrito
// y los datos para dibujar; la nube de puntos la descarga aparte.
import { dev } from '$app/environment';
import { cargarEconomia } from '$lib/economia/cargar.js';
import { ESTADOS, ROTULOS } from '$lib/economia/estados.js';
import { escribirLista } from '$lib/vivienda/lista.js';
import { aTexto } from '$lib/guion.js';

export function load() {
	const { cifras, guion, serie, grupos, lineaEdicion } = cargarEconomia();
	return {
		guion,
		serie,
		grupos,
		lineaEdicion,
		compartir: { titulo: aTexto(guion.cabecera.titulo), descripcion: aTexto(guion.cabecera.entradilla) },
		// Solo mientras se escribe (npm run dev): la lista de cifras y los avisos. No se publican.
		ayuda: dev ? { cifras: escribirLista(cifras), estados: ESTADOS, rotulos: ROTULOS, avisos: guion.avisos } : null
	};
}
