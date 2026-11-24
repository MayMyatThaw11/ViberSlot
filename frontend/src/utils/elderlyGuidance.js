export function buildElderlyGuidance(result = {}) {
  const reasons = []
  const actions = []
  const isScam = result.prediction === 'SCAM'
  const urls = result.urls || []
  const intel = urls[0]?.apivoid || null
  const hasReputation = intel && ['ok', 'cached'].includes(intel.status)
  const addReason = (reason) => { if (!reasons.includes(reason)) reasons.push(reason) }
  const addAction = (action) => { if (!actions.includes(action)) actions.push(action) }

  addReason(isScam ? 'modelScam' : 'modelLegitimate')
  if (urls.length) addReason('urlFound')
  if (intel) {
    if (intel.is_shortened_url) addReason('shortenedUrl')
    if (intel.risk_score != null && Number(intel.risk_score) >= 40) addReason('elevatedUrlRisk')
    if (Number(intel.blacklist_detections || 0) > 0) addReason('blacklist')
    if (intel.is_phishing_heuristic === true) addReason('phishing')
    if (intel.is_suspicious_domain === true) addReason('suspiciousDomain')
    if (intel.is_domain_recent === true) addReason('recentDomain')
    if (intel.redirect_found === true) addReason('redirect')
    if (!hasReputation) addReason('reputationUnavailable')
  }

  if (isScam || reasons.some((reason) => ['elevatedUrlRisk', 'blacklist', 'phishing', 'suspiciousDomain', 'recentDomain'].includes(reason))) {
    addAction('avoidLinks')
    addAction('protectInformation')
    addAction('verifySender')
    addAction('blockReport')
  } else {
    addAction('cautiousLinks')
    addAction('verifyRequests')
  }
  return { summary: isScam ? 'scamSummary' : 'legitimateSummary', detectedReasons: reasons, recommendedActions: actions }
}

export function getElderlyDisplayState(result = {}) {
  const urls = result.urls || []
  const intel = urls[0]?.apivoid || null
  const isScam = result.prediction === 'SCAM'
  const hasVerifiedUrlRisk = urls.some(({ apivoid = {} }) => (
    Number(apivoid.risk_score) >= 40 || Number(apivoid.blacklist_detections || 0) > 0 ||
    apivoid.is_phishing_heuristic === true || apivoid.is_suspicious_domain === true ||
    apivoid.redirect_found === true
  ))
  const hasUrl = urls.length > 0
  return {
    isScam,
    hasUrl,
    hasVerifiedUrlRisk,
    showDetailedGuidance: isScam || hasVerifiedUrlRisk,
    showCompactUrlStatus: !isScam && hasUrl && !hasVerifiedUrlRisk,
    reputationAvailable: Boolean(intel && ['ok', 'cached'].includes(intel.status)),
  }
}
