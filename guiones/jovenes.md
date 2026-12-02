---
titulo: ¿Chicos de derechas, chicas de izquierdas?
entradilla: En el último año, los hombres de 18 a 24 años se sitúan de media en el {ideo_h_18_24_ult} de la escala ideológica del CIS, y las mujeres en el {ideo_m_18_24_ult}; el centro está en el 5,5. En 2021 los separaban {brecha_18_24_21} puntos; ahora, {brecha_18_24_ult}. La distancia la han abierto ellos.
firma: Guillermo Astiaso
---

<!--
CÓMO SE EDITA ESTE ARCHIVO

Aquí está todo el texto de la historia. Mismo formato que guiones/vivienda.md y guiones/economia.md:
- La cabecera, entre las dos líneas «---»: titulo, entradilla y firma.
- Cada «## nombre» es un paso; el nombre elige lo que muestra el gráfico (lista en src/lib/jovenes/estados.js).
- Las cifras van entre llaves, como {ideo_h_18_24_ult}. Salen de static/datos/jovenes/texto.json. Con «npm run dev»,
  la lista completa aparece al pie de la historia.
  - Las medias y las distancias en la escala (1 a 10) salen con un decimal; con «:2», con dos: {ideo_h_18_24_ult:2}.
  - Los porcentajes, como en las otras historias: {der_h_18_24_ult}, {der_h_18_24_ult:0} (sin decimales).
- El apartado final «## rotulos» lleva los textos cortos de los gráficos.

Cortes semestrales: S1, de enero a junio (seis barómetros); S2, de julio a diciembre (cinco: no hay barómetro en agosto).
-->

## nube

El CIS pide a cada entrevistado que se sitúe en una escala del 1 (izquierda) al 10 (derecha). En los {barometros} barómetros publicados entre {primer_mes} y {ultimo_mes} hay {entrevistas_jovenes} entrevistas a personas de 18 a 24 años: unas {jovenes_por_barometro} por barómetro, pocas para mirar mes a mes, así que esta historia las agrupa por semestres.

Cada punto es una de ellas, en su lugar de la escala: {puntos_por_barometro} por barómetro, elegidas en proporción a la ponderación.

## nube-sexo

En 2021, ellos se situaban de media en el {ideo_h_18_24_21} y ellas en el {ideo_m_18_24_21}. Los separaban {brecha_18_24_21} puntos.

## serie

La distancia se abrió en 2022. En 2021 era de {brecha_18_24_21} puntos; en el segundo semestre de 2022, de {brecha_sem_2022s2}. Y ahí se quedó: entre {meseta_min} y {meseta_max} en los {meseta_semestres} semestres que van hasta finales de 2025.

En el último año, de {ult_desde} a {ult_hasta}, es de {brecha_18_24_ult}, con un margen de ±{brecha_mg_18_24_ult}. Los barómetros de 2026 la dan algo mayor que en los tres años y medio anteriores, pero dos encuestas mucho más grandes no lo confirman. En las preelectorales del CIS (los rombos), la distancia era de {pre23_brecha_18_24} en {pre23_campo}, con {pre23_entrevistas} entrevistas, y es de {pre26_brecha_18_24} en {pre26_campo}, con {pre26_entrevistas}: la diferencia ({pre_salto}) es menor que su margen de error.

Lo que sí confirman es el tamaño: desde hace más de tres años, ellos y ellas están a un punto de distancia, más o menos.

## serie

El primer salto es de ellos: de 2021 a 2023 pasan del {ideo_h_18_24_21} al {ideo_h_a2023}, mientras ellas apenas se mueven ({ideo_m_18_24_21} y {ideo_m_a2023}).

En 2024 se desplazan los dos hacia la derecha, casi lo mismo, y la distancia no cambia. Coincide con dos cambios de método del CIS, en el enunciado de la pregunta y en la ponderación. No parecen la causa: el movimiento aparece también sin ponderar, y los mayores de 45 años, con la misma pregunta, no se mueven ({ideo_45_mas_a2023} y {ideo_45_mas_a2024}).

El último movimiento es de ellas, y es de vuelta: en 2026 están en el {ideo_m_a2026}, después del {ideo_m_2024_2025} de 2024 y 2025 y cerca del {ideo_m_a2023} de 2023. Ellos se quedan donde habían llegado: {ideo_h_2024_2025} y {ideo_h_a2026}.

**De punta a punta, quienes se han movido son ellos: del {ideo_h_18_24_21} de 2021 al {ideo_h_18_24_ult} del último año. Ellas, del {ideo_m_18_24_21} al {ideo_m_18_24_ult}.**

## bloques

En 2021 se colocaba en la derecha, del 7 al 10, el {der_h_18_24_21:0} de ellos. En el último año, el {der_h_18_24_ult:0}: tantos como en la izquierda ({izq_h_18_24_ult:0}).

Entre ellas, la izquierda pasa del {izq_m_18_24_21:0} al {izq_m_18_24_ult:0}. También hay más mujeres jóvenes en la derecha que en 2021 (del {der_m_18_24_21:0} al {der_m_18_24_ult:0}): lo que se vacía es el centro y el grupo de las que no se situaban.

## edades

No es solo cosa de los más jóvenes. De 25 a 34 años la distancia pasa de {brecha_25_34_21} a {brecha_25_34_ult} puntos. A partir de los 45 es pequeña. Entre los mayores de 65 no hay una distancia clara: en los barómetros, ellas se sitúan algo más a la derecha; en la gran encuesta preelectoral de {pre26_campo}, no.

## abuelos

En 2021, los hombres de 18 a 24 años y los de más de 65 estaban en el mismo punto: {ideo_h_18_24_21} y {ideo_h_65_mas_21}. En el último año, {ideo_h_18_24_ult} y {ideo_h_65_mas_ult}.

No ocurrió a la vez. Los jóvenes se movieron hacia la derecha entre 2022 y 2024; los mayores, hacia la izquierda después: del {ideo_h_65_mas_a2024} de 2024 al {ideo_h_65_mas_a2026} de 2026.

**En 2021 no había distancia entre abuelos y nietos. Hoy es de {nietos_abuelos_abs_ult} puntos.**

## generaciones

¿Han cambiado los jóvenes o han llegado otros jóvenes? Los datos apuntan a las dos cosas. Cuanto más joven es la generación, mayor es la distancia entre ellos y ellas: {brecha_coh_1986_1990_ult} puntos entre los nacidos de 1986 a 1990, {brecha_coh_1991_1996_ult} entre los de 1991 a 1996, {brecha_coh_1997_2002_ult} entre los de 1997 a 2002 y {brecha_coh_2003_2008_ult} entre los nacidos desde 2003.

Y dentro de cada generación también se ha abierto. Los nacidos entre 1997 y 2002 tenían de 19 a 24 años en 2021 y estaban a {brecha_coh_1997_2002_21} puntos. Hoy, con cinco años más, están a {brecha_coh_1997_2002_ult}.

## religion

Hay otra pregunta en la que los más jóvenes van a contracorriente. A partir de los 35 años baja el porcentaje que se declara católico, practicante o no: entre los mayores de 65, del {cat_65_mas_21:0} al {cat_65_mas_ult:0}. De 25 a 34 baja poco. De 18 a 24 años sube, del {cat_18_24_21} al {cat_18_24_ult}: ya son tantos como entre los de 25 a 34 ({cat_25_34_ult}).

## religion-sexo

Toda la subida es de ellos: del {cat_h_18_24_21} al {cat_h_18_24_ult}. Entre ellas no cambia: {cat_m_18_24_21} y {cat_m_18_24_ult}.

En 2021 había más católicas que católicos entre los jóvenes. Ahora es al revés.

## religion-ideologia

¿Es una vuelta a la religión o es el mismo giro, visto desde otra pregunta? Algo menos de la mitad es lo segundo. Entre los hombres jóvenes de derecha se declara católico el {cat_h_der_fin:0} y entre los de izquierda el {cat_h_izq_fin:0}, lo mismo que hace cuatro años. Lo que ha cambiado es cuántos hay en cada lado: si el reparto ideológico fuese el de 2021 y 2022, los católicos habrían pasado del {cat_h_j_ini} al {cat_h_j_contrafactual}, y no al {cat_h_j_fin}.

El resto de la subida está en el centro: entre los que se colocan en el 5 o el 6, los católicos pasan del {cat_h_centro_ini:0} al {cat_h_centro_fin:0}.

## letra-pequena

No obstante, hay que tomar los datos con algo de cautela. Cada semestre reúne entre {n_semestre_min} y {n_semestre_max} entrevistas por sexo, y el último solo tiene {semestre_fin_barometros} barómetros: los márgenes son anchos, sobre todo al final.

Cada vez es más difícil encontrar mujeres jóvenes para la encuesta: en 2021 eran el {mujeres_muestra_2021:0} de los entrevistados de 18 a 24 años y en 2026 el {mujeres_muestra_2026:0}. El CIS lo compensa dando más peso a cada una, y eso hace sus cifras menos estables.

Y los barómetros solo entrevistan a personas con nacionalidad española.

## cierre

Todos los datos de esta historia están en [*Barómetro a barómetro*](https://gastiaso.github.io/barometros/), con su método y sus márgenes de error.

## rotulos

nube: Cada punto, una entrevista a una persona de 18 a 24 años, elegida en proporción a la ponderación
nube_2021: Resaltadas, las entrevistas de 2021
escala: Escala ideológica: 1, izquierda; 10, derecha
no_se_situa: No se sitúa
media_2021: Media de 2021
hombres: Hombres
mujeres: Mujeres
hombres_jovenes: Hombres de 18 a 24
hombres_mayores: Hombres de 65 y más
distancia: Distancia entre los dos
punto_medio: Centro de la escala (5,5)
preelectoral: Preelectorales del CIS ({pre23_campo} y {pre26_campo})
mas_derecha: Más a la derecha
mas_izquierda: Más a la izquierda
izquierda: Izquierda (1-4)
centro: Centro (5-6)
derecha: Derecha (7-10)
metodo: Cambios de método del CIS: el enunciado de la pregunta (octubre de 2023) y la ponderación (enero de 2024)
ultimo_semestre: El segundo semestre de 2026 solo tiene {semestre_fin_barometros} barómetros
ultimo: Último año: de {ult_desde} a {ult_hasta}
media_final: A la derecha, la media del último año
anio2021: 2021
ultimo_corto: Último año
generaciones: Año de nacimiento aproximado: año de la entrevista menos edad. Junto a 2021 y al último año, las edades que tenían
generacion_sin_2021: En 2021 solo tenían 18 años: no se compara
catolicos: Se declara católico, practicante o no
catolicos_jovenes: Se declara católico, practicante o no. De 18 a 24 años
anio_parcial: El último punto va de enero a {ultimo_mes}
periodo_ini: 2021-2022
periodo_fin: 2025-2026
reparto: Bajo cada bloque, qué parte de ellos se sitúa en él en cada periodo
fuente: Barómetros del CIS. Media de autoubicación entre quienes se sitúan en la escala. Ponderación homogénea con nivel de estudios. Bandas: margen de error al 95 %.
fuente_religion: Barómetros del CIS. Porcentaje sobre el total de entrevistados. Ponderación homogénea con nivel de estudios. Bandas: margen de error al 95 %.
