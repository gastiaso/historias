<!--
	La nube: entrevistas a personas de 18 a 24 años, elegidas en proporción a la ponderación, cada una en su lugar
	de la escala ideológica (del 1 al 10; aparte, quien no se sitúa). La altura dentro de la franja es al azar.
	En «nube-sexo» la nube se parte en dos franjas, ellos arriba y ellas abajo (sin color: por posición), se
	resaltan las entrevistas de 2021 y aparece la media de cada uno, con la distancia entre las dos en teja.
	Se pinta en canvas; los puntos se descargan al abrir la página.
-->
<script>
	import { onMount } from 'svelte';
	import { Tween, prefersReducedMotion } from 'svelte/motion';
	import { MediaQuery } from 'svelte/reactivity';
	import { cubicInOut } from 'svelte/easing';
	import { base } from '$app/paths';
	import { decimal, entero } from '$lib/formato.js';
	import { azarFijo, partir } from '$lib/graficos/comun.js';

	let { w, h, zona, visible, partida, etiquetas, a2021, rotulos, fs } = $props();

	/** @type {HTMLCanvasElement} */
	let lienzo;
	/** @type {{ ideo: number[], sexo: number[], a2021: number[], x: number[] } | null} */
	let puntos = $state.raw(null);
	const sep = new Tween(0, { duration: 1000, easing: cubicInOut });
	const oscuro = new MediaQuery('prefers-color-scheme: dark', false);

	$effect(() => {
		sep.set(partida ? 1 : 0, { duration: prefersReducedMotion.current ? 0 : 1000 });
	});

	onMount(async () => {
		const r = await fetch(`${base}/datos/jovenes/puntos.json`);
		const p = await r.json();
		puntos = { ideo: p.ideo, sexo: p.sexo, a2021: p.a2021, x: p.x };
	});

	// Columnas: del 1 al 10 y, tras un hueco, la de quien no se sitúa.
	const HUECO = 0.7;
	const cw = $derived((zona.right - zona.left) / (10 + HUECO + 1));
	const xValor = (v) => zona.left + (v - 0.5) * cw;
	const xCol = (k) => (k === 0 ? zona.left + (10 + HUECO + 0.5) * cw : xValor(k));
	const cab = $derived(fs * 1.8);
	const franjas = $derived.by(() => {
		const alto = zona.bottom - zona.top;
		const medio = (alto - fs * 1.2) / 2;
		return {
			una: { t: zona.top, alto },
			h: { t: zona.top + cab, alto: medio - cab },
			m: { t: zona.top + medio + fs * 1.2 + cab, alto: medio - cab }
		};
	});

	const pos = $derived.by(() => {
		if (!puntos) return null;
		const n = puntos.ideo.length;
		const x = new Float32Array(n);
		const y0 = new Float32Array(n);
		const y1 = new Float32Array(n);
		for (let i = 0; i < n; i++) {
			x[i] = xCol(puntos.ideo[i]) + (puntos.x[i] / 100 - 0.5) * cw * 0.84;
			const a = azarFijo(i);
			y0[i] = franjas.una.t + a * franjas.una.alto;
			const f = puntos.sexo[i] ? franjas.m : franjas.h;
			y1[i] = f.t + a * f.alto;
		}
		return { x, y0, y1, n };
	});

	$effect(() => {
		if (!lienzo || !pos) return;
		oscuro.current; // repintar si cambia el modo de color
		const t = sep.current;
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
		const tinta = css.getPropertyValue('--tinta');
		const r = w < 640 ? 1 : 1.3;
		const a21 = puntos.a2021;
		// Por tandas: un solo trazado con miles de círculos falla en silencio en algunos motores.
		const TANDA = 400;
		const pintar = (cuales, estilo, alfa, radio) => {
			if (alfa <= 0) return;
			c.fillStyle = estilo;
			c.globalAlpha = alfa;
			let k = 0;
			c.beginPath();
			for (let i = 0; i < pos.n; i++) {
				if (!cuales(i)) continue;
				const y = pos.y0[i] + (pos.y1[i] - pos.y0[i]) * t;
				c.moveTo(pos.x[i] + radio, y);
				c.arc(pos.x[i], y, radio, 0, 6.2832);
				if (++k % TANDA === 0) {
					c.fill();
					c.beginPath();
				}
			}
			c.fill();
		};
		// Al partirse, las entrevistas de 2021 pasan a tinta y las demás se atenúan.
		pintar((i) => !a21[i], gris, 1 - 0.45 * t, r);
		pintar((i) => a21[i], gris, 1 - t, r);
		pintar((i) => a21[i], tinta, 0.62 * t, r * (1 + 0.2 * t));
		c.globalAlpha = 1;
	});

	const medias = $derived([
		{ s: 'h', d: a2021.h, f: franjas.h, nombre: rotulos.hombres },
		{ s: 'm', d: a2021.m, f: franjas.m, nombre: rotulos.mujeres }
	]);
	const globo = (m) =>
		`${m.nombre}, 2021\n${rotulos.media_2021}: ${decimal(m.d.v, 2)} (${decimal(m.d.lo, 2)}–${decimal(m.d.hi, 2)})\n${entero(m.d.n)} entrevistas`;
	const yDist = $derived(franjas.h.t + franjas.h.alto + fs * 0.6);
	const xNo = $derived(xCol(0));
</script>

<div class="capa" class:oculta={!visible || !puntos} aria-hidden="true">
	<canvas bind:this={lienzo} style="width:{w}px;height:{h}px"></canvas>
	<svg width={w} height={h} class:oculta={!etiquetas}>
		<text class="r" x={zona.left} y={zona.top - 10} font-size={fs}>{partida ? rotulos.nube_2021 : rotulos.nube}</text>

		<!-- Eje: del 1 al 10 y la columna de quien no se sitúa -->
		{#each [1, 2, 3, 4, 5, 6, 7, 8, 9, 10] as v}
			<text class="r" x={xValor(v)} y={zona.bottom + fs + 6} font-size={fs} text-anchor="middle">{v}</text>
		{/each}
		{#each partir(rotulos.no_se_situa, 6) as t, k}
			<text class="r" x={xNo} y={zona.bottom + fs + 6 + k * (fs + 2)} font-size={fs * 0.9} text-anchor="middle">{t}</text>
		{/each}
		{#each partir(rotulos.escala, Math.floor((zona.right - zona.left) / (fs * 0.56))) as t, k}
			<text class="r" x={zona.left} y={zona.bottom + fs * 3.4 + 12 + k * (fs + 3)} font-size={fs}>{t}</text>
		{/each}

		<!-- Ellos y ellas: nombre de la franja, media de 2021 y la distancia -->
		<g class="cambia" class:oculta={!partida}>
			{#each medias as m}
				<text class="r fuerte" x={zona.left} y={m.f.t - fs * 0.6} font-size={fs}>{m.nombre}</text>
				<line class="media" x1={xValor(m.d.v)} x2={xValor(m.d.v)} y1={m.f.t - 4} y2={m.f.t + m.f.alto + 4} />
				<rect class="toque" x={xValor(m.d.v) - 8} y={m.f.t - 4} width="16" height={Math.max(0, m.f.alto + 8)} data-globo={globo(m)} />
				<text class="r fuerte" x={xValor(m.d.v) + 5} y={m.f.t - fs * 0.6} font-size={fs}>{rotulos.media_2021}: {decimal(m.d.v)}</text>
			{/each}
			<line class="distancia" x1={xValor(a2021.m.v)} x2={xValor(a2021.h.v)} y1={yDist} y2={yDist} />
			<text class="r fuerte" x={xValor(a2021.h.v) + 8} y={yDist + fs * 0.35} font-size={fs}>{decimal(a2021.brecha.v)}</text>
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
		pointer-events: none;
	}

	.media {
		stroke: var(--tinta);
		stroke-width: 2;
	}

	.toque {
		fill: transparent;
	}

	.distancia {
		stroke: var(--teja);
		stroke-width: 4;
		stroke-linecap: round;
	}
</style>
