---
titulo: Dos países mirando la misma economía
entradilla: En 2021, izquierda y derecha coincidían en que la economía de España iba mal. En el último año la ve bien el {esp_izq_ult:0} de quienes se sitúan en la izquierda y el {esp_der_ult:0} de quienes se sitúan en la derecha.
firma: Guillermo Astiaso
---

<!--
CÓMO SE EDITA ESTE ARCHIVO

Aquí está todo el texto de la historia. Mismo formato que guiones/vivienda.md:
- La cabecera, entre las dos líneas «---»: titulo, entradilla y firma.
- Cada «## nombre» es un paso; el nombre elige lo que muestra el gráfico (lista en src/lib/economia/estados.js).
- Las cifras van entre llaves, como {esp_izq_ult}, {esp_izq_ult:0} (sin decimales) o {esp_izq_ult:margen}.
  Salen de static/datos/economia/texto.json. Con «npm run dev», la lista completa aparece al pie de la historia.
- El apartado final «## rotulos» lleva los textos cortos de los gráficos.
-->

## nube

Cada mes, el CIS hace dos preguntas seguidas sobre economía: cómo calificaría usted su situación económica personal y cómo calificaría la de España. Lee cuatro respuestas: muy buena, buena, mala o muy mala. Cada punto es una de las {entrevistas} entrevistas de los {barometros_economia} barómetros que las incluyen, de {primer_mes} a {ultimo_mes}.

## nube-personal

En color, quienes dicen que su situación es buena o muy buena. En el último año, de {ult_desde} a {ult_hasta}, son el {per_total_ult}.

## nube-espana

Las mismas personas, preguntadas por la economía del país: la ve buena o muy buena el {esp_total_ult}. Son {dist_total_ult} puntos menos.

**A mí me va bien; a España, no tanto.**

## linea-total

En 2021, con la pandemia reciente, la distancia era todavía mayor: el {per_total_21:0} decía que le iba bien y solo el {esp_total_21:0} veía bien la economía de España. Desde entonces, la opinión sobre el país ha subido hasta el {esp_total_ult:0}. La opinión sobre lo propio se ha movido mucho menos.

## bloques-espana

Pero esa subida no es igual en todos. El CIS pide a cada entrevistado que se sitúe en una escala del 1 (izquierda) al 10 (derecha). En 2021, quienes se colocan del 1 al 4 y quienes se colocan del 7 al 10 veían mal la economía del país: la consideraba buena el {esp_izq_21} de los primeros y el {esp_der_21} de los segundos.

## bloques-espana

En el último año, la ve bien el {esp_izq_ult} de la izquierda y el {esp_der_ult} de la derecha: las dos cifras suben, pero la primera mucho más. Son {dist_esp_ult} puntos de distancia, y ha crecido todos los años: {dist_esp_2021} en 2021, {dist_esp_2023} en 2023, {dist_esp_2025} en 2025.

El centro (5 y 6) se queda en el {esp_centro_ult}: mucho más cerca de la derecha que de la izquierda.

## bloques-personal

Con la economía de cada uno no pasa lo mismo. En el último año dice que le va bien el {per_izq_ult} de la izquierda y el {per_der_ult} de la derecha: {dist_per_ult} puntos de distancia. En 2021 eran {dist_per_21}.

## paradoja

Dicho de otra forma: en 2021, la distancia entre «mi economía» y «la del país» era casi la misma en los tres grupos: {dist_propia_izq_21}, {dist_propia_centro_21} y {dist_propia_der_21} puntos. En el último año es de {dist_propia_izq_ult} puntos en la izquierda, {dist_propia_centro_ult} en el centro y {dist_propia_der_ult} en la derecha.

**En la derecha, la distancia apenas se ha movido. En la izquierda casi se ha cerrado.**

## ingresos

¿Depende de cómo le va a cada uno? El CIS pregunta también por los ingresos del hogar. En la izquierda, la opinión sobre la economía del país mejora con los ingresos: del {esp_izq_ing1:0} en los hogares que ingresan menos de 1.100 euros al mes al {esp_izq_ing6:0} en los que pasan de 5.000. En la derecha no se mueve: entre el {esp_der_ing_min} y el {esp_der_ing_max} en los seis tramos.

## ingresos-personal

No es que unos y otros vivan en economías distintas. Preguntados por la suya, las respuestas suben a la vez con los ingresos: en los hogares de menos de 1.100 euros dice que le va bien el {per_izq_ing1:0} de la izquierda y el {per_der_ing1:0} de la derecha; en los de más de 5.000, el {per_izq_ing6:0} y el {per_der_ing6:0}.

A igualdad de ingresos, entre unos y otros hay de {dif_per_ing_min} a {dif_per_ing_max} puntos al hablar de su economía. Al hablar de la del país, de {dif_esp_ing_min} a {dif_esp_ing_max}.

**Sobre su bolsillo se parecen. Sobre el país, no.**

## edad

La distancia existe en todas las edades, pero es menor entre los jóvenes: {dist_esp_18_24} puntos de 18 a 24 años y {dist_esp_65_mas} entre los mayores de 65. La diferencia la pone la izquierda: ve bien la economía del país el {esp_izq_65_mas:0} de sus mayores de 65 y el {esp_izq_18_24:0} de sus jóvenes de 18 a 24.

## lecturas

Estos datos no dicen quién acierta. Puede que la derecha no vea una mejora que existe, que la izquierda vea más de la que hay, o las dos cosas a la vez. O que parte de la gente haya cambiado de casilla en la escala, y no de opinión sobre la economía: los grupos no son los mismos al principio y al final, como se ve más abajo. De {primer_mes} a {ultimo_mes} hubo siempre el mismo presidente del Gobierno, así que tampoco se puede separar la ideología de la simpatía por quien gobierna.

Las elecciones del 29 de noviembre pueden cambiar eso. Si llega otro Gobierno, los barómetros siguientes darán una pista: si la distancia se mantiene, se estrecha o se da la vuelta.

## letra-pequena

Tres avisos. Los grupos no tienen la misma gente al principio y al final: en 2021 se colocaba en el 1 o el 2 el {peso_t1_21:0} de los entrevistados y en el último año el {peso_t1_ult:0}; quienes no se sitúan en la escala pasan del {peso_sin_21:0} al {peso_sin_ult:0}.

«Regular» es una respuesta que el entrevistador no lee, y se recoge cada vez menos: en la economía personal, del {regular_per_21:0} al {regular_per_ult:0}. Por eso esta historia no dice que la economía personal haya mejorado. Contando solo a quienes eligen entre buena y mala, apenas cambia: del {sinreg_per_izq_21:0} al {sinreg_per_izq_ult:0} en la izquierda, y en la derecha sigue en el {sinreg_per_der_ult:0}.

Y las series llevan una ponderación homogénea, para poder comparar los años de antes y de después de noviembre de 2023, cuando el CIS empezó a ponderar por nivel de estudios.

## cierre

Todos los datos de esta historia, mes a mes y por grupos, están en [*Barómetro a barómetro*](https://gastiaso.github.io/barometros/), con su método y sus márgenes de error.

## rotulos

nube: Cada punto, una entrevista. Muestra elegida en proporción a la ponderación
personal: Economía personal buena o muy buena
espana: Economía de España buena o muy buena
izquierda: Izquierda (1-4)
centro: Centro (5-6)
derecha: Derecha (7-10)
hueco: En marzo de 2022 el barómetro no hizo estas preguntas
ultimo: Último año: de {ult_desde} a {ult_hasta}
media_final: A la derecha, la media del último año
anio2021: 2021
ultimo_corto: Último año
sin_ingresos: No da sus ingresos el {sin_ingresos:0} de los entrevistados
nube_ultimo: En color, el último año
sin_ubicar: No se sitúa en la escala el {peso_sin_ult:0} de los entrevistados
fuente: Barómetros del CIS. Porcentaje que califica la situación de buena o muy buena sobre el total de entrevistados. Ponderación homogénea con nivel de estudios. Bandas: margen de error al 95 %.
