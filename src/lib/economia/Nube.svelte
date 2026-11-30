<!--
	La nube: una muestra de entrevistas de cada barómetro, un punto por entrevista, elegida en proporción a la
	ponderación para que se parezca a las cifras del texto. Cada barómetro ocupa una columna del mismo ancho.
	Al colorearse, solo en el último año: en azul quien califica de buena su economía; en teja, la de España.
	Se pinta en canvas; los puntos se descargan al abrir la página.
-->
<script>
	import { onMount } from 'svelte';
	import { Tween, prefersReducedMotion } from 'svelte/motion';
	import { MediaQuery } from 'svelte/reactivity';
	import { cubicOut } from 'svelte/easing';
	import { base } from '$app/paths';
	import { azarFijo, numeroMes } from '$lib/graficos/comun.js';

	let { w, h, zona, visible, color, etiquetas, meses, sinPregunta, ultimo, rotulos, fs } = $props();

	/** @type {HTMLCanvasElement} */
	let lienzo;
	/** @type {{ mes: number[], dia: number[], ult: number[], per: number[], esp: number[] } | null} */
	let puntos = $state.raw(null);
	// Cuánto color hay (0 a 1) y de qué medida a qué medida se pasa (0 = personal, 1 = España).
	const tono = new Tween(0, { duration: 900, easing: cubicOut });
	const medida = new Tween(0, { duration: 900, easing: cubicOut });
	const oscuro = new MediaQuery('prefers-color-scheme: dark', false);

	$effect(() => {
		const ms = prefersReducedMotion.current ? 0 : 900;
		tono.set(color ? 1 : 0, { duration: ms });
		if (color) medida.set(color === 'esp' ? 1 : 0, { duration: ms });
	});

	onMount(async () => {
		const r = await fetch(`${base}/datos/economia/puntos.json`);
		const p = await r.json();
		puntos = { mes: p.mes, dia: p.dia, ult: p.ult, per: p.per, esp: p.esp };
	});

	const nb = $derived(meses.length);
	const ancho = $derived(zona.right - zona.left);

	// Posiciones: x por barómetro (con un poco de dispersión dentro de su columna), y al azar pero fija.
	const pos = $derived.by(() => {
		if (!puntos) return null;
		const n = puntos.mes.length;
		const x = new Float32Array(n);
		const y = new Float32Array(n);
		const alto = zona.bottom - zona.top;
		for (let i = 0; i < n; i++) {
			x[i] = zona.left + ((puntos.mes[i] + 0.04 + (0.92 * puntos.dia[i]) / 100) / nb) * ancho;
			y[i] = zona.top + azarFijo(i) * alto;
		}
		return { x, y, n };
	});

	// Años bajo la nube, centrados en sus barómetros.
	const años = $derived.by(() => {
		const out = [];
		let a = null;
		let desde = 0;
		meses.forEach((m, k) => {
			const año = m.slice(0, 4);
			if (año !== a) {
				if (a) out.push({ t: a, x: zona.left + ((desde + k) / 2 / nb) * ancho });
				a = año;
				desde = k;
			}
		});
		out.push({ t: a, x: zona.left + ((desde + nb) / 2 / nb) * ancho });
		return out;
	});
	// Corchete del último año, sobre sus columnas.
	const tramo = $derived({
		a: zona.left + (meses.indexOf(ultimo.desde) / nb) * ancho,
		b: zona.left + ((meses.indexOf(ultimo.hasta) + 1) / nb) * ancho
	});

	$effect(() => {
		if (!lienzo || !pos) return;
		oscuro.current; // repintar si cambia el modo de color
		const t = tono.current;
		const m = medida.current;
		const dpr = window.devicePixelRatio || 1;
		const W = Math.round(w * dpr);
		const H = Math.round(h * dpr);
		if (lienzo.width !== W || lienzo.height !== H) {
			lienzo.width = W;
			lienzo.height = H;
		}
		const c = lienzo.getContext('2d');
		c.setTransform(dpr, 0, 0, dpr, 0, 0);
		c.clearRect(0, 0, w, h);
		const css = getComputedStyle(lienzo);
		const gris = css.getPropertyValue('--nube');
		const teja = css.getPropertyValue('--teja');
		const azul = css.getPropertyValue('--azul');
		const r = w < 640 ? 0.95 : 1.25;
		const { ult, per, esp } = puntos;
		// Se pinta por tandas: un solo trazado con 20.000 círculos falla en silencio en algunos motores
		// (Firefox con aceleración gráfica en Windows).
		const TANDA = 400;
		const pintar = (cuales, estilo, alfa, radio) => {
			if (alfa <= 0) return;
			c.fillStyle = estilo;
			c.globalAlpha = alfa;
			let k = 0;
			c.beginPath();
			for (let i = 0; i < pos.n; i++) {
				if (!cuales(i)) continue;
				c.moveTo(pos.x[i] + radio, pos.y[i]);
				c.arc(pos.x[i], pos.y[i], radio, 0, 6.2832);
				if (++k % TANDA === 0) {
					c.fill();
					c.beginPath();
				}
			}
			c.fill();
		};
		const grande = r * (1 + 0.25 * t);
		// Fuera del último año, la nube se atenúa al colorear.
		pintar((i) => !ult[i], gris, 1 - 0.55 * t, r);
		// Último año: en gris y, encima, el color de la medida que toque (al cambiar de medida se cruzan las dos).
		pintar((i) => ult[i] && !((per[i] && m < 1) || (esp[i] && m > 0)), gris, 1, r);
		pintar((i) => ult[i] && ((per[i] && m < 1) || (esp[i] && m > 0)), gris, 1 - t, r);
		pintar((i) => ult[i] && per[i], azul, t * (1 - m), grande);
		pintar((i) => ult[i] && esp[i], teja, t * m, grande);
		c.globalAlpha = 1;
	});
</script>

<div class="capa" class:oculta={!visible || !puntos} aria-hidden="true">
	<canvas bind:this={lienzo} style="width:{w}px;height:{h}px"></canvas>
	<svg width={w} height={h} class:oculta={!etiquetas}>
		<text class="r" x={zona.left} y={zona.top - 10} font-size={fs}>{rotulos.nube}</text>
		{#each años as a}
			<text class="r" x={a.x} y={zona.bottom + fs + 6} font-size={fs} text-anchor="middle">{a.t}</text>
		{/each}
		<g class="cambia" class:oculta={!color}>
			<path class="corchete" d="M{tramo.a},{zona.bottom + fs * 2 + 16}v-5H{tramo.b}v5" />
			<text class="r fuerte" x={tramo.b} y={zona.bottom + fs * 3 + 20} font-size={fs} text-anchor="end">{rotulos.nube_ultimo}</text>
		</g>
	</svg>
</div>

<style>
	.capa,
	canvas,
	svg {
		position: absolute;
		inset: 0;
	}

	.capa,
	svg,
	.cambia {
		transition: opacity 0.6s;
	}

	.oculta {
		opacity: 0;
	}

	.corchete {
		fill: none;
		stroke: var(--tinta-2);
		stroke-width: 1;
	}
</style>
