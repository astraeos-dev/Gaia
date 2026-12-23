import MARK from './astraeos-mark.json'

/**
 * Le logo d'Astræos (scripts/make-astraeos.py) : le nom complet, dont le æ est un « ə » et un « e » liés par une barre
 * commune, ou ce symbole seul. L'encre est la couleur du texte voisin, le point est à l'or du thème. `animated` : il se
 * trace une fois, à l'affichage (src/index.css) ; la hauteur se règle par une classe, la largeur suit.
 */
export default function Astraeos({ variant = 'logotype', animated = false, className = '' }) {
  const { viewBox, letters = [], trace, stroke, dot } = MARK[variant]
  return (
    <svg viewBox={viewBox} role="img" aria-label="Astræos" className={`w-auto ${animated ? 'astraeos-anime' : ''} ${className}`}>
      {letters.map(({ rank, d }) => (
        <path key={d} d={d} fillRule="evenodd" className="astraeos-lettre fill-current" style={{ '--rang': rank }} />
      ))}
      <path
        d={trace}
        pathLength="1"
        fill="none"
        strokeWidth={stroke}
        strokeLinecap="round"
        strokeLinejoin="round"
        className="astraeos-trait stroke-current"
      />
      {/* Le point est centré sur l'origine de son groupe, pour grandir depuis son centre. */}
      <g transform={`translate(${dot.cx} ${dot.cy})`}>
        <circle r={dot.r} className="astraeos-point fill-or" />
      </g>
    </svg>
  )
}
