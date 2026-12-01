<!--
	El gráfico de la historia de la economía: decide qué capa se ve en cada estado y dónde se dibuja.
	En el móvil, las tarjetas suben por encima, así que el dibujo va en la parte de arriba de la pantalla.
	Cada dato enseña su % y su n en un globo (atributo data-globo; ver $lib/motor/margenes.js).
	El color es el de la medida (teja, economía de España; azul, economía personal). Los bloques ideológicos no
	llevan color propio: se distinguen por rótulo, intensidad y forma de la marca.
-->
<script>
	import { prefersReducedMotion } from 'svelte/motion';
	import Nube from './Nube.svelte';
	import Lineas from './Lineas.svelte';
	import Filas from './Filas.svelte';
	import { margenes } from '$lib/motor/margenes.js';

	let { estado, progreso, primero, enPortada, movil, serie, grupos, rotulos } = $props();

	let w = $state(375);
	let h = $state(740);

	const fs = $derived(w < 640 ? 10 : 12);
	const zona = $derived(
		movil
			? { top: 58, bottom: Math.round(h * 0.56), left: 16, right: w - 16 }
			: { top: 72, bottom: h - 96, left: 8, right: w - 8 }
	);

	const CAPA = {
		nube: 'nube',
		'nube-personal': 'nube',
		'nube-espana': 'nube',
		'linea-total': 'lineas',
		'bloques-espana': 'lineas',
		'bloques-personal': 'lineas',
		lecturas: 'lineas',
		'letra-pequena': 'lineas',
		cierre: 'lineas',
		paradoja: 'filas',
		ingresos: 'filas',
		'ingresos-personal': 'filas',
		edad: 'filas'
	};
	const capa = $derived(CAPA[estado]);
	const color = $derived(estado === 'nube-personal' ? 'per' : estado === 'nube-espana' ? 'esp' : null);

	// Las líneas se dibujan con el scroll solo la primera vez que aparecen, y sin animación si así se ha pedido.
	const revelado = $derived(
		prefersReducedMotion.current || !primero || estado !== 'linea-total' ? 1 : Math.min(1, progreso / 0.35)
	);
</script>

<div class="grafico" bind:clientWidth={w} bind:clientHeight={h} use:margenes={{ selector: '[data-globo]', dato: 'globo' }}>
	<Nube {w} {h} {zona} {fs} meses={serie.meses} sinPregunta={serie.sin_pregunta} ultimo={serie.ultimo} {rotulos}
		visible={capa === 'nube'} {color} etiquetas={!enPortada} />
	<Lineas {w} {h} {zona} {fs} {estado} {revelado} {serie} {rotulos} visible={capa === 'lineas'} />
	<Filas {w} {h} {zona} {fs} {estado} {grupos} {rotulos} visible={capa === 'filas'} />

	<p class="fuente" class:oculta={enPortada} style="top: {zona.bottom + fs * 5 + 24}px" aria-hidden="true">{rotulos.fuente}</p>
</div>

<style>
	.grafico {
		position: absolute;
		inset: 0;
	}

	.fuente {
		position: absolute;
		left: 16px;
		right: 16px;
		margin: 0;
		max-width: 34rem;
		font: 400 0.6875rem/1.35 var(--f-rotulo);
		color: var(--tinta-3);
		transition: opacity 0.5s;
	}

	.oculta {
		opacity: 0;
		pointer-events: none;
	}

	@media (min-width: 900px) {
		.fuente {
			top: auto !important;
			bottom: 24px;
			left: 8px;
			font-size: 0.75rem;
		}
	}
</style>
