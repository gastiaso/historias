<!--
	Gráficos de filas (lo que dibujan lo decide vistas.js). Cada fila lleva dos marcas sobre un eje horizontal,
	unidas por un tramo con su valor encima.
	- edades y generaciones: media de ellos (punto lleno) y de ellas (anillo) en la escala ideológica, en 2021
	  (atenuada) y en el último año; el tramo, en teja, es la distancia entre los dos.
	- religion-ideologia: porcentaje de católicos entre los hombres de 18 a 24 años de cada bloque, en 2021-2022
	  (anillo) y en 2025-2026 (punto lleno), en azul; el tramo es el cambio.
-->
<script>
	import { partir } from '$lib/graficos/comun.js';

	let { w, h, zona, fs, visible, vista } = $props();

	const car = $derived(fs * 0.56);
	const R = $derived(fs * 0.5);
	const lh = $derived(fs + 3);

	const anchoTitulos = $derived(Math.max(...vista.filas.map((f) => Math.max(f.titulo.length, f.sub.length))) * car + 12);
	// La leyenda, en tantas líneas como haga falta.
	const leyenda = $derived.by(() => {
		let x = 0;
		let y = 0;
		const items = vista.leyenda.map((l) => {
			const ancho = l.t.length * car + (l.forma === 'distancia' || l.forma === 'referencia' ? 38 : 30);
			if (x > 0 && x + ancho > zona.right - zona.left) {
				x = 0;
				y += fs + 6;
			}
			const p = { ...l, x, y };
			x += ancho + 4;
			return p;
		});
		return { alto: y, items };
	});
	const e = $derived.by(() => {
		const l = zona.left + anchoTitulos;
		const r = zona.right - fs * 1.2;
		const t = zona.top + leyenda.alto + fs * 2.2 + 8;
		const b = zona.bottom - fs - 8;
		const n = vista.filas.length;
		const [d0, d1] = vista.dominio;
		return { l, r, t, b, x: (v) => l + ((v - d0) / (d1 - d0)) * (r - l), y: (i) => t + ((i + 0.5) / n) * (b - t), paso: (b - t) / n };
	});
	const pie = $derived(e.b + fs * 2 + 14);
	const notas = $derived(partir(vista.notas.join(' '), Math.floor((zona.right - zona.left) / car)));
</script>

<svg class="capa" class:oculta={!visible} width={w} height={h} aria-hidden="true">
	{#key vista.id}
		<g class="entra">
			<!-- Leyenda -->
			{#each leyenda.items as l}
				<g transform="translate({zona.left + l.x + R}, {zona.top + l.y})">
					{#if l.forma === 'distancia'}
						<line class="union distancia" x1={-R} x2={R + 8} y1="0" y2="0" />
					{:else if l.forma === 'referencia'}
						<line class="referencia" x1={-R} x2={R + 8} y1="0" y2="0" />
					{:else}
						<circle class="marca {l.forma} {l.clase}" r={R} />
					{/if}
					<text class="r fuerte" x={R + (l.forma === 'distancia' || l.forma === 'referencia' ? 14 : 6)} y={fs * 0.35} font-size={fs}>{l.t}</text>
				</g>
			{/each}

			<!-- Eje -->
			{#if vista.referencia != null}
				<line class="referencia" x1={e.x(vista.referencia)} x2={e.x(vista.referencia)} y1={e.t - 4} y2={e.b} />
			{/if}
			{#each vista.ticks as g, k}
				<line class="rejilla" x1={e.x(g)} x2={e.x(g)} y1={e.t - 4} y2={e.b} />
				<text class="r" x={e.x(g)} y={e.b + fs + 6} text-anchor="middle" font-size={fs}
					>{vista.formato(g)}{k === vista.ticks.length - 1 ? vista.unidad : ''}</text>
			{/each}
			{#if vista.eje}
				<text class="r" x={e.r} y={e.b + fs * 2 + 10} text-anchor="end" font-size={fs}>{vista.eje}</text>
			{/if}

			{#each vista.filas as f, i}
				{@const y = e.y(i)}
				{#if f.separa}
					<line class="rejilla" x1={zona.left} x2={e.r} y1={y - e.paso / 2} y2={y - e.paso / 2} />
				{/if}
				{#if f.titulo}
					<text class="r fuerte" x={zona.left} y={y - fs * 0.2} font-size={fs}>{f.titulo}</text>
					<text class="r" x={zona.left} y={y + fs * 1} font-size={fs}>{f.sub}</text>
				{:else}
					<text class="r" x={zona.left} y={y + fs * 0.35} font-size={fs}>{f.sub}</text>
				{/if}
				<g class:tenue={f.tenue}>
					{#if f.aviso}
						{#each partir(f.aviso, Math.floor((e.r - e.l) / car)) as t, k}
							<text class="r" x={e.l} y={y + fs * 0.35 + k * lh} font-size={fs}>{t}</text>
						{/each}
					{/if}
					{#if f.union}
						{@const xs = f.marcas.map((m) => e.x(m.v))}
						<line class="union {f.union.clase}" x1={Math.min(...xs)} x2={Math.max(...xs)} y1={y} y2={y} />
						<text class="r fuerte" x={(Math.min(...xs) + Math.max(...xs)) / 2} y={y - R - 4} text-anchor="middle" font-size={fs}>{f.union.t}</text>
					{/if}
					{#each f.marcas as m}
						<circle class="marca {m.forma} {m.clase}" cx={e.x(m.v)} cy={y} r={R} data-globo={m.g} />
					{/each}
				</g>
			{/each}

			{#each notas as t, k}
				<text class="r" x={zona.left} y={pie + (vista.eje ? fs + 4 : 0) + k * lh} font-size={fs}>{t}</text>
			{/each}
		</g>
	{/key}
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

	.entra {
		animation: entra 0.5s;
	}

	@keyframes entra {
		from {
			opacity: 0;
		}
	}

	.rejilla {
		stroke: var(--raya);
		stroke-width: 1;
	}

	.referencia {
		stroke: var(--tinta-3);
		stroke-dasharray: 4 3;
	}

	.tenue {
		opacity: 0.5;
	}

	.union {
		stroke-width: 3;
		stroke-linecap: round;
	}

	.union.distancia {
		stroke: var(--teja);
	}

	.union.cambio {
		stroke: var(--tinta-3);
		stroke-width: 1.5;
	}

	.marca.tinta {
		--c: var(--tinta);
	}

	.marca.azul {
		--c: var(--azul);
	}

	.marca.lleno {
		fill: var(--c);
		stroke: var(--papel);
		stroke-width: 1;
	}

	.marca.anillo {
		fill: var(--papel);
		stroke: var(--c);
		stroke-width: 2;
	}
</style>
