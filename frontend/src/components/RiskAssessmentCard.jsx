export default function RiskAssessmentCard({ result }) {
  const risk = result.prediction === 'SCAM' ? 'HIGH' : 'LOW'
  const score = Math.max(0, Math.min(100, Number(result.confidence) || 0))
  return <div className={`result-card risk-card risk-card-${risk.toLowerCase()}`}><div className="card-topline"><span>RISK ASSESSMENT</span><span className={`risk-badge risk-${risk.toLowerCase()}`}>{risk} RISK</span></div><div className="risk-score"><strong>{score.toFixed(2)}</strong><span>/ 100</span></div><p className="result-caption">Confidence-based risk score</p><div className="risk-progress"><div style={{ width: `${score}%` }} /></div><div className="risk-scale"><span>LOW</span><span>MEDIUM</span><span>HIGH</span></div><div className="risk-confidence"><span>MODEL CONFIDENCE</span><strong>{score.toFixed(2)}%</strong></div></div>
}
