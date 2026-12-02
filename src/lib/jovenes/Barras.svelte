<!--
	Paso «bloques»: el reparto de los jóvenes de 18 a 24 años entre izquierda (1-4), centro (5-6) y derecha (7-10),
	por sexo, en 2021 y en el último año. Barras divergentes: el centro, partido por la mitad sobre una línea común;
	la izquierda crece hacia la izquierda y la derecha hacia la derecha. Así la posición dice qué es cada tramo sin
	usar colores. Quien no se sitúa en la escala, aparte, a la derecha.
-->
<script>
	import { decimal, entero, porcentaje } from '$lib/formato.js';
	import { partir } from '$lib/graficos/comun.js';

	let { w, h, zona, fs, visible, grupos, rotulos } = $props();

	const car = $derived(fs * 0.56);
	const NOMBRE = $derived({ izq: rotulos.izquierda, centro: rotulos.centro, der: rotulos.derecha, sin: rotulos.no_se_situa });
	const SEXO = $derived({ h: rotulos.hombres, m: rotulos.mujeres });

	const filas = $derived(
		grupos.bloques.map((b) => ({
			...b,
			titulo: b.cuando === '2021' ? SEXO[b.s] : '',
			sub: b.cuando === '2021' ? rotulos.anio2021 : rotulos.ultimo_corto
		}))
	);
	const anchoTitulos = $derived(Math.max(...filas.map((f) => Math.max(f.titulo.length, f.sub.length))) * car + 12);
	const anchoSin = $derived(Math.max(fs * 4.2, ...partir(NOMBRE.sin, 9).map((t) => t.length * car)));

	const e = $derived.by(() => {
		const l = zona.left + anchoTitulos;
		const r = zona.right - anchoSin - 10;
		const maxI = Math.max(...filas.map((f) => f.izq.v + f.centro.v / 2));
		const maxD = Math.max(...filas.map((f) => f.der.v + f.centro.v / 2));
		const k = (r - l) / (maxI + maxD);
		const t = zona.top + fs * 3.6;
		const b = zona.bottom - fs * 2;
		const alto = (b - t) / (filas.length + 0.6);
		return { l, r, k, cx: l + maxI * k, t, b, alto, y: (i) => t + (i + 0.5 + (i >= 2 ? 0.6 : 0)) * alto, xs: r + 10 };
	});
	const grosor = $derived(Math.max(0, Math.min(e.alto * 0.62, fs * 2.6)));

	function tramos(f) {
		const c = f.centro.v * e.k;
		const i = f.izq.v * e.k;
		const d = f.der.v * e.k;
		return [
			{ b: 'izq', x: e.cx - c / 2 - i, w: i, d: f.izq },
			{ b: 'centro', x: e.cx - c / 2, w: c, d: f.centro },
			{ b: 'der', x: e.cx + c / 2, w: d, d: f.der }
		];
	}
	const globo = (f, b) =>
		`${SEXO[f.s]}, ${f.sub.toLowerCase()}\n${NOMBRE[b]}: ${porcentaje(f[b].v)} (${decimal(f[b].lo)}–${porcentaje(f[b].hi)})\n${entero(f[b].n)} entrevistas`;
	const cabeza = $derived(zona.top + fs * 1.2);
</script>

<svg class="capa" class:oculta={!visible} width={w} height={h} aria-hidden="true">
	<!-- Cabeceras: dónde está cada bloque -->
	<text class="r fuerte" x={e.l} y={cabeza} font-size={fs}>← {NOMBRE.izq}</text>
	<text class="r fuerte" x={e.r} y={cabeza} font-size={fs} text-anchor="end">{NOMBRE.der} →</text>
	<text class="r fuerte" x={e.cx} y={cabeza + fs + 5} font-size={fs} text-anchor="middle">{NOMBRE.centro}</text>
	{#each partir(NOMBRE.sin, 9) as t, k}
		<text class="r" x={e.xs} y={cabeza + k * (fs + 3)} font-size={fs}>{t}</text>
	{/each}

	<line class="eje" x1={e.cx} x2={e.cx} y1={e.t - 6} y2={e.y(filas.length - 1) + grosor / 2 + 6} />

	{#each filas as f, i}
		{@const y = e.y(i)}
		{#if f.titulo}
			<text class="r fuerte" x={zona.left} y={y - fs * 0.2} font-size={fs}>{f.titulo}</text>
			<text class="r" x={zona.left} y={y + fs * 1} font-size={fs}>{f.sub}</text>
		{:else}
			<text class="r" x={zona.left} y={y + fs * 0.35} font-size={fs}>{f.sub}</text>
		{/if}
		{#each tramos(f) as t}
			<rect class="tramo {t.b}" class:antes={f.cuando === '2021'} x={t.x} y={y - grosor / 2} width={Math.max(0, t.w)} height={grosor} data-globo={globo(f, t.b)} />
			{#if t.w > fs * 2.8}
				<text class="cifra {t.b}" x={t.x + t.w / 2} y={y + fs * 0.36} font-size={fs} text-anchor="middle">{porcentaje(t.d.v, 0)}</text>
			{/if}
		{/each}
		<rect class="tramo sin" x={e.xs} y={y - grosor / 2} width={Math.max(1, f.sin.v * e.k)} height={grosor} data-globo={globo(f, 'sin')} />
		<text class="r" x={e.xs + f.sin.v * e.k + 4} y={y + fs * 0.36} font-size={fs}>{porcentaje(f.sin.v, 0)}</text>
	{/each}

	<text class="r" x={zona.left} y={e.b + fs + 6} font-size={fs}>{rotulos.ultimo}</text>
</svg>

<style>
	.capa {
		position: absolute;
		inset: 0;
		transition: opacity 0.6s;
	}

	.oculta {
		opacity: 0;
		pointer-events: none;
	}

	.eje {
		stroke: var(--tinta-3);
		stroke-dasharray: 3 3;
	}

	.tramo {
		stroke: var(--papel);
		stroke-width: 1.5;
	}

	.tramo.izq,
	.tramo.der {
		fill: var(--tinta-2);
	}

	.tramo.centro {
		fill: var(--raya);
	}

	.tramo.sin {
		fill: var(--papel-claro);
		stroke: var(--tinta-3);
		stroke-width: 1;
		stroke-dasharray: 2 2;
	}

	.tramo.antes {
		fill-opacity: 0.55;
	}

	.cifra {
		font-family: var(--f-rotulo);
		font-weight: 600;
		fill: var(--papel);
		pointer-events: none;
	}

	.cifra.centro {
		fill: var(--tinta);
	}
</style>
