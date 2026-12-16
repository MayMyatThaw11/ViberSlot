import './CircuitBackground.css'

// Each route ends at a pad. The highlighted stroke follows the same geometry.
const routes = [
  'M-4 84 H62 L104 126 H174 L210 162 H242',
  'M-4 228 H46 L86 188 H138 L176 226 V268',
  'M26 -4 V34 L54 62 H130 L166 98 H218 L258 138 H298',
  'M-4 312 H32 L66 278 V246 L92 220 H124',
]
const pads = [[242,162], [176,268], [298,138], [124,220], [104,126], [46,228], [218,98], [66,278]]

export default function CircuitBackground() {
  return <div className="circuits" aria-hidden="true">
    {['nw', 'ne', 'se', 'sw'].map((corner, index) => (
      <svg key={corner} className={corner} viewBox="0 0 320 340" focusable="false"
        style={{ '--phase': -index * 3.7 + 's' }}>
        <g className="traces">
          <path d="M-4 106 H54 L96 148 H162 L196 182 H218
            M104 126 V110 L78 84 M218 98 V64 L192 38 V0
            M-4 206 H38 L78 166 H112 M46 228 V250 L20 276 H0
            M66 278 L94 306 V340 M-4 330 H40 L74 296
            M-4 48 H20 L36 64 M148 0 V36 L184 72 H196" />
          {routes.map(d => <path key={d} d={d} />)}
        </g>
        <g className="pads">
          {pads.map(([cx, cy]) => <circle key={cx} cx={cx} cy={cy} r="3" />)}
        </g>
        {routes.map((d, i) => (i + index) % 2 === 0 &&
          <path key={d} className="signal" d={d} pathLength="100"
            style={{ '--delay': -i * 4.2 + 's' }} />)}
      </svg>
    ))}
  </div>
}
