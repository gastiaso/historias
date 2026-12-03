<!--
	El gráfico de la historia de jóvenes: decide qué capa se ve en cada estado y dónde se dibuja.
	En el móvil, las tarjetas suben por encima, así que el dibujo va en la parte de arriba de la pantalla.
	Cada dato enseña su valor, su margen y sus entrevistas en un globo (atributo data-globo; ver $lib/motor/margenes.js).
	Hombres y mujeres no llevan color: forma de la marca y rótulo. La distancia, en teja; la religión, en azul.
-->
<script>
	import { prefersReducedMotion } from 'svelte/motion';
	import Nube from './Nube.svelte';
	import Lineas from './Lineas.svelte';
	import Barras from './Barras.svelte';
	import Filas from './Filas.svelte';
	import { CAPA, LARGOS, esReligion, vistaFilas, vistaLineas } from './vistas.js';
	import { margenes } from '$lib/motor/margenes.js';

	let { estado, progreso, primero, enPortada, movil, serie, grupos, larga, rotulos } = $props();

	let w = $state(375);
	let h = $state(740);

	const fs = $derived(w < 640 ? 10 : 12);
	const zona = $derived(
		movil
			? { top: 58, bottom: Math.round(h * 0.56), left: 16, right: w - 16 }
			: { top: 72, bottom: h - 150, left: 8, right: w - 8 }
	);

	const capa = $derived(CAPA[estado]);
	// Cada capa conserva su último estado mientras se desvanece.
	let ultimoLineas = $state('serie');
	let ultimoFilas = $state('edades');
	$effect(() => {
		if (capa === 'lineas') ultimoLineas = estado;
		if (capa === 'filas') ultimoFilas = estado;
	});
	const lineas = $derived(vistaLineas(capa === 'lineas' ? estado : ultimoLineas, serie, grupos, rotulos, larga));
	const filas = $derived(vistaFilas(capa === 'filas' ? estado : ultimoFilas, grupos, rotulos, serie.pais.ultimo.v));

	// La serie se dibuja con el scroll solo la primera vez que aparece, y sin animación si así se ha pedido.
	const revelado = $derived(
		prefersReducedMotion.current || !primero || estado !== 'serie' ? 1 : Math.min(1, progreso / 0.35)
	);
	const fuente = $derived(
		LARGOS.has(estado)
			? esReligion(estado) ? rotulos.fuente_larga_religion : rotulos.fuente_larga
			: esReligion(estado) ? rotulos.fuente_religion : rotulos.fuente
	);
</script>

<div class="grafico" bind:clientWidth={w} bind:clientHeight={h} use:margenes={{ selector: '[data-globo]', dato: 'globo' }}>
	<Nube {w} {h} {zona} {fs} visible={capa === 'nube'} partida={estado === 'nube-sexo'} etiquetas={!enPortada}
		a2021={serie.a2021} {rotulos} />
	<Lineas {w} {h} {zona} {fs} visible={capa === 'lineas'} vista={lineas} {revelado} />
	<Barras {w} {h} {zona} {fs} visible={capa === 'barras'} {grupos} {rotulos} />
	<Filas {w} {h} {zona} {fs} visible={capa === 'filas'} vista={filas} />

	<p class="fuente" class:oculta={enPortada} style="top: {zona.bottom + fs * 7 + 30}px" aria-hidden="true">{fuente}</p>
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
