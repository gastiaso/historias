// Qué puede mostrar el gráfico en cada paso de la historia de jóvenes.
// En el guion, cada «## nombre» elige uno de estos estados.
export const ESTADOS = {
	nube: 'Nube de entrevistas a personas de 18 a 24 años, repartidas por la escala ideológica',
	'nube-sexo': 'La nube se parte: hombres arriba y mujeres abajo, con las entrevistas de 2021 resaltadas y la media de cada uno',
	serie: 'Dos líneas por semestres: hombres y mujeres de 18 a 24 años, con su margen y la distancia en teja. La primera vez se dibuja con el scroll',
	bloques: 'Barras: izquierda, centro y derecha, por sexo, en 2021 y en el último año',
	edades: 'Por grupo de edad: la distancia entre hombres y mujeres, en 2021 y en el último año',
	abuelos: 'Dos líneas por semestres: hombres de 18 a 24 años y hombres de 65 y más',
	generaciones: 'Por año de nacimiento: la distancia entre hombres y mujeres, en 2021 y en el último año',
	religion: 'Líneas por años: porcentaje que se declara católico en cada grupo de edad, con el de 18 a 24 resaltado',
	'religion-sexo': 'Líneas por años: católicos de 18 a 24 años, hombres y mujeres',
	'religion-ideologia': 'Hombres de 18 a 24 años: católicos en la izquierda, el centro y la derecha, en 2021-2022 y en 2025-2026',
	'letra-pequena': 'Vuelven las dos líneas de hombres y mujeres (paso de texto)',
	cierre: 'Las dos líneas de hombres y mujeres, para cerrar'
};

// Textos cortos que usan los gráficos. Van en el apartado «## rotulos» del guion.
export const ROTULOS = {
	nube: 'Rótulo de la nube (tiene que decir cómo se ha elegido la muestra)',
	nube_2021: 'Rótulo de la nube cuando se resaltan las entrevistas de 2021',
	escala: 'Eje de la escala ideológica',
	no_se_situa: 'Columna de la nube con quien no se sitúa en la escala',
	media_2021: 'Etiqueta de la media de cada sexo en la nube',
	hombres: 'Hombres (de 18 a 24 años, salvo que se diga otra cosa)',
	mujeres: 'Mujeres',
	hombres_jovenes: 'Línea de los hombres de 18 a 24 años en el paso «abuelos»',
	hombres_mayores: 'Línea de los hombres de 65 y más en el paso «abuelos»',
	distancia: 'Leyenda de la distancia (en teja)',
	media_pais: 'Leyenda de la línea de referencia: la media de todos los entrevistados en el último año',
	preelectoral: 'Leyenda de los rombos: las encuestas preelectorales del CIS, de contraste',
	mas_derecha: 'Eje vertical de las medias: hacia arriba',
	mas_izquierda: 'Eje vertical de las medias: hacia abajo',
	izquierda: 'Nombre del bloque de izquierda (1-4)',
	centro: 'Nombre del bloque de centro (5-6)',
	derecha: 'Nombre del bloque de derecha (7-10)',
	metodo: 'Nota de la marca entre 2023 y 2024 (cambios de método del CIS)',
	ultimo_semestre: 'Nota del último semestre, con trazo discontinuo',
	ultimo: 'Nota con las fechas del último año',
	media_final: 'Nota: la cifra al final de cada línea es la media del último año',
	anio2021: 'Etiqueta de las filas de 2021',
	ultimo_corto: 'Etiqueta de las filas del último año',
	generaciones: 'Nota: cómo se calcula el año de nacimiento',
	generacion_sin_2021: 'Fila de 2021 de la generación más joven, que no se compara',
	catolicos: 'Medida de los gráficos de religión',
	catolicos_jovenes: 'Medida del paso «religion-sexo», que solo cuenta a los de 18 a 24 años',
	anio_parcial: 'Nota del último año de las líneas de religión, que no está completo',
	periodo_ini: 'Leyenda: primer periodo del paso «religion-ideologia»',
	periodo_fin: 'Leyenda: segundo periodo del paso «religion-ideologia»',
	reparto: 'Nota: qué es el porcentaje bajo cada bloque en el paso «religion-ideologia»',
	fuente: 'Fuente y medida de los gráficos de ideología, al pie',
	fuente_religion: 'Fuente y medida de los gráficos de religión, al pie'
};
