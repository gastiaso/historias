<!--
	Gráficos de filas, con el porcentaje en horizontal (0 a 100 %). Cada fila es un grupo y lleva varias marcas.
	- paradoja: una fila por bloque y momento (2021 y último año); marcas: economía de España (punto lleno, teja) y
	  economía personal (anillo, azul), unidas por un tramo cuya longitud es la distancia entre las dos.
	- ingresos e ingresos-personal: una fila por tramo de ingresos del hogar; marcas: izquierda, centro y derecha.
	- edad: una fila por grupo de edad; marcas: izquierda y derecha en la economía de España, unidas por un tramo.
	Los bloques se distinguen por forma e intensidad, no por color: círculo (izquierda), rombo (centro) y anillo (derecha).
-->
<script>
	import { decimal, entero, porcentaje } from '$lib/formato.js';
	import { partir } from '$lib/graficos/comun.js';

	let { w, h, zona, estado, grupos, rotulos, visible, fs } = $props();

	const NOMBRE = $derived({ izq: rotulos.izquierda, centro: rotulos.centro, der: rotulos.derecha });
	const car = $derived(fs * 0.56);

	const globo = (titulo, nombre, d) =>
		`${titulo}\n${nombre}: ${porcentaje(d.v)} (${decimal(d.lo)}–${porcentaje(d.hi)})\n${entero(d.n)} entrevistas`;

	/** Lo que se dibuja en cada estado: filas con sus marcas, leyenda y nota. */
	const vista = $derived.by(() => {
		if (estado === 'paradoja') {
			return {
				medida: null,
				union: true,
				leyenda: [{ forma: 'lleno', k: 'esp', t: rotulos.espana }, { forma: 'anillo', k: 'per', t: rotulos.personal }],
				nota: rotulos.ultimo,
				filas: grupos.paradoja.map((f) => {
					const cuando = f.cuando === '2021' ? rotulos.anio2021 : rotulos.ultimo_corto;
					return {
						titulo: f.cuando === '2021' ? NOMBRE[f.b] : '',
						sub: cuando,
						separa: f.cuando === '2021',
						distancia: f.per.v - f.esp.v,
						marcas: [
							{ forma: 'lleno', k: 'esp', d: f.esp, g: globo(`${NOMBRE[f.b]}, ${cuando.toLowerCase()}`, rotulos.espana, f.esp) },
							{ forma: 'anillo', k: 'per', d: f.per, g: globo(`${NOMBRE[f.b]}, ${cuando.toLowerCase()}`, rotulos.personal, f.per) }
						]
					};
				})
			};
		}
		if (estado === 'edad') {
			return {
				medida: 'esp',
				union: true,
				leyenda: [{ forma: 'lleno', k: 'esp', t: rotulos.izquierda }, { forma: 'anillo', k: 'esp', t: rotulos.derecha }],
				nota: `${rotulos.espana}. ${rotulos.ultimo}`,
				filas: grupos.edad.map((f) => ({
					titulo: f.g,
					sub: '',
					separa: true,
					distancia: f.izq.esp.v - f.der.esp.v,
					marcas: [
						{ forma: 'anillo', k: 'esp', d: f.der.esp, g: globo(`${f.g} años`, rotulos.derecha, f.der.esp) },
						{ forma: 'lleno', k: 'esp', d: f.izq.esp, g: globo(`${f.g} años`, rotulos.izquierda, f.izq.esp) }
					]
				}))
			};
		}
		const k = estado === 'ingresos-personal' ? 'per' : 'esp';
		return {
			medida: k,
			union: false,
			leyenda: [{ forma: 'lleno', k, t: rotulos.izquierda }, { forma: 'rombo', k, t: rotulos.centro }, { forma: 'anillo', k, t: rotulos.derecha }],
			nota: `${k === 'esp' ? rotulos.espana : rotulos.personal}, por ingresos mensuales del hogar. ${rotulos.sin_ingresos}. ${rotulos.ultimo}`,
			filas: grupos.ingresos.map((f) => ({
				titulo: f.g,
				sub: '',
				separa: true,
				distancia: null,
				marcas: [
					{ forma: 'anillo', k, d: f.der[k], g: globo(f.g, rotulos.derecha, f.der[k]) },
					{ forma: 'rombo', k, d: f.centro[k], g: globo(f.g, rotulos.centro, f.centro[k]) },
					{ forma: 'lleno', k, d: f.izq[k], g: globo(f.g, rotulos.izquierda, f.izq[k]) }
				]
			}))
		};
	});

	const anchoTitulos = $derived(Math.max(...vista.filas.map((f) => Math.max(f.titulo.length, f.sub.length))) * car + 10);
	// La leyenda va en una línea si cabe; si no, una entrada por línea.
	const leyenda = $derived.by(() => {
		let x = 0;
		const enLinea = vista.leyenda.map((l) => {
			const p = { ...l, x, y: 0 };
			x += l.t.length * car + 34;
			return p;
		});
		if (x <= zona.right - zona.left) return { alto: 0, items: enLinea };
		return { alto: (vista.leyenda.length - 1) * (fs + 6), items: vista.leyenda.map((l, i) => ({ ...l, x: 0, y: i * (fs + 6) })) };
	});
	const e = $derived.by(() => {
		const l = zona.left + anchoTitulos;
		const r = zona.right - fs * 2.2;
		const t = zona.top + leyenda.alto + fs * 2.4 + 8;
		const b = zona.bottom - fs - 8;
		const n = vista.filas.length;
		return { l, r, t, b, x: (v) => l + (v / 100) * (r - l), y: (i) => t + ((i + 0.5) / n) * (b - t), paso: (b - t) / n };
	});
	const R = $derived(fs * 0.5);
	const pie = $derived(e.b + fs * 2 + 14);
</script>

<svg class="capa" class:oculta={!visible} width={w} height={h} aria-hidden="true">
	{#key estado}
		<g class="entra">
			<!-- Leyenda -->
			{#each leyenda.items as l}
				<g transform="translate({zona.left + l.x + R}, {zona.top + l.y})">
					{#if l.forma === 'rombo'}
						<rect class="marca rombo {l.k}" x={-R * 0.85} y={-R * 0.85} width={R * 1.7} height={R * 1.7} transform="rotate(45)" />
					{:else}
						<circle class="marca {l.forma} {l.k}" r={R} />
					{/if}
					<text class="r fuerte" x={R + 6} y={fs * 0.35} font-size={fs}>{l.t}</text>
				</g>
			{/each}

			<!-- Eje -->
			{#each [0, 25, 50, 75, 100] as g}
				<line class="rejilla" x1={e.x(g)} x2={e.x(g)} y1={e.t} y2={e.b} />
				<text class="r" x={e.x(g)} y={e.b + fs + 6} text-anchor="middle" font-size={fs}>{g}{g === 100 ? ' %' : ''}</text>
			{/each}

			{#each vista.filas as f, i}
				{@const y = e.y(i)}
				{#if f.separa && i > 0}
					<line class="rejilla" x1={zona.left} x2={e.r} y1={y - e.paso / 2} y2={y - e.paso / 2} />
				{/if}
				{#if f.titulo}
					<text class="r fuerte" x={zona.left} y={y + (f.sub ? -fs * 0.25 : fs * 0.35)} font-size={fs}>{f.titulo}</text>
				{/if}
				{#if f.sub}
					<text class="r" x={zona.left} y={y + (f.titulo ? fs * 0.95 : fs * 0.35)} font-size={fs}>{f.sub}</text>
				{/if}
				{#if vista.union}
					{@const xs = f.marcas.map((m) => e.x(m.d.v))}
					<line class="union" x1={Math.min(...xs)} x2={Math.max(...xs)} y1={y} y2={y} />
					<text class="r fuerte" x={(Math.min(...xs) + Math.max(...xs)) / 2} y={y - R - 4} text-anchor="middle" font-size={fs}>{decimal(Math.abs(f.distancia))}</text>
				{/if}
				{#each f.marcas as m}
					{#if m.forma === 'rombo'}
						<rect class="marca rombo {m.k}" x={-R * 0.85} y={-R * 0.85} width={R * 1.7} height={R * 1.7}
							transform="translate({e.x(m.d.v)}, {y}) rotate(45)" data-globo={m.g} />
					{:else}
						<circle class="marca {m.forma} {m.k}" cx={e.x(m.d.v)} cy={y} r={R} data-globo={m.g} />
					{/if}
				{/each}
			{/each}

			{#each partir(vista.nota, Math.floor((zona.right - zona.left) / car)) as l, i}
				<text class="r" x={zona.left} y={pie + i * (fs + 3)} font-size={fs}>{l}</text>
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

	@media (prefers-reduced-motion: reduce) {
		.entra {
			animation: none;
		}
	}

	.rejilla {
		stroke: var(--raya);
		stroke-width: 1;
	}

	.union {
		stroke: var(--tinta-3);
		stroke-width: 1.5;
	}

	.marca.esp {
		--c: var(--teja);
	}

	.marca.per {
		--c: var(--azul);
	}

	.marca.lleno {
		fill: var(--c);
		stroke: var(--papel);
		stroke-width: 1;
	}

	.marca.rombo {
		fill: color-mix(in srgb, var(--c) 55%, var(--papel));
		stroke: var(--c);
		stroke-width: 1.2;
	}

	.marca.anillo {
		fill: var(--papel);
		stroke: var(--c);
		stroke-width: 2;
	}
</style>
