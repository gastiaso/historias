// Qué puede mostrar el gráfico en cada paso de la historia de la economía.
// En el guion, cada «## nombre» elige uno de estos estados.
export const ESTADOS = {
	nube: 'Nube gris de entrevistas',
	'nube-personal': 'La nube se colorea en el último año: quien califica de buena su situación económica',
	'nube-espana': 'La nube se colorea en el último año: quien califica de buena la situación económica de España',
	'linea-total': 'Dos líneas mes a mes, todos los entrevistados: economía de España y economía personal. La primera vez se dibuja con el scroll',
	'bloques-espana': 'Economía de España buena en tres líneas: izquierda, centro y derecha',
	'bloques-personal': 'Economía personal buena en tres líneas: izquierda, centro y derecha',
	paradoja: 'Por bloque, en 2021 y en el último año: la distancia entre la economía de España y la personal',
	ingresos: 'Por ingresos del hogar: economía de España buena en izquierda, centro y derecha',
	'ingresos-personal': 'Por ingresos del hogar: economía personal buena en izquierda, centro y derecha',
	edad: 'Por edad: economía de España buena en la izquierda y en la derecha',
	lecturas: 'Vuelven las tres líneas de la economía de España (paso de texto)',
	'letra-pequena': 'Las tres líneas de la economía de España (paso de texto)',
	cierre: 'Las tres líneas de la economía de España, para cerrar'
};

// Textos cortos que usan los gráficos. Van en el apartado «## rotulos» del guion.
export const ROTULOS = {
	nube: 'Rótulo de la nube (tiene que decir cómo se ha elegido la muestra)',
	nube_ultimo: 'Rótulo de la nube cuando se colorea el último año',
	personal: 'Leyenda: economía personal buena o muy buena',
	espana: 'Leyenda: economía de España buena o muy buena',
	izquierda: 'Nombre del bloque de izquierda (1-4)',
	centro: 'Nombre del bloque de centro (5-6)',
	derecha: 'Nombre del bloque de derecha (7-10)',
	hueco: 'Nota del mes sin preguntas de economía',
	ultimo: 'Nota con las fechas del último año',
	media_final: 'Nota: la cifra al final de cada línea es la media del último año',
	anio2021: 'Etiqueta de las filas de 2021 en el paso «paradoja»',
	ultimo_corto: 'Etiqueta de las filas del último año en el paso «paradoja»',
	sin_ingresos: 'Nota sobre quien no da sus ingresos',
	sin_ubicar: 'Nota sobre quien no se sitúa en la escala ideológica',
	fuente: 'Fuente y medida, al pie del gráfico'
};
