import { useEffect, useState } from 'react'

export default function RiskGauge({ riskScore, riskLabel }) {
    const [animatedScore, setAnimatedScore] = useState(0)

    useEffect(() => {
        // Animate the score from 0 to target
        let frame
        const duration = 1500
        const start = performance.now()
        const animate = (now) => {
            const elapsed = now - start
            const progress = Math.min(elapsed / duration, 1)
            // Ease-out cubic
            const eased = 1 - Math.pow(1 - progress, 3)
            setAnimatedScore(eased * riskScore)
            if (progress < 1) frame = requestAnimationFrame(animate)
        }
        frame = requestAnimationFrame(animate)
        return () => cancelAnimationFrame(frame)
    }, [riskScore])

    const angle = (animatedScore / 100) * 180 - 90 // -90 to +90 degrees
    const circumference = Math.PI * 120 // half circle
    const filledArc = (animatedScore / 100) * circumference

    const getColor = (score) => {
        if (score < 30) return { text: 'text-green-400', bg: 'from-green-500 to-emerald-400', badge: 'risk-badge-low', glow: 'shadow-green-500/30' }
        if (score < 60) return { text: 'text-amber-400', bg: 'from-amber-500 to-yellow-400', badge: 'risk-badge-moderate', glow: 'shadow-amber-500/30' }
        return { text: 'text-red-400', bg: 'from-red-500 to-rose-400', badge: 'risk-badge-high', glow: 'shadow-red-500/30' }
    }

    const colors = getColor(riskScore)

    return (
        <div className={`glass-card p-6 flex flex-col items-center justify-center`}>
            <h3 className="section-title mb-6">Heart Attack Risk Score</h3>

            {/* SVG Gauge */}
            <div className="relative w-64 h-36">
                <svg viewBox="0 0 260 140" className="w-full h-full">
                    {/* Background arc */}
                    <path
                        d="M 10 130 A 120 120 0 0 1 250 130"
                        fill="none"
                        stroke="rgba(255,255,255,0.05)"
                        strokeWidth="16"
                        strokeLinecap="round"
                    />
                    {/* Gradient definition */}
                    <defs>
                        <linearGradient id="gaugeGradient" x1="0%" y1="0%" x2="100%" y2="0%">
                            <stop offset="0%" stopColor="#22c55e" />
                            <stop offset="40%" stopColor="#f59e0b" />
                            <stop offset="75%" stopColor="#ef4444" />
                            <stop offset="100%" stopColor="#dc2626" />
                        </linearGradient>
                    </defs>
                    {/* Colored arc */}
                    <path
                        d="M 10 130 A 120 120 0 0 1 250 130"
                        fill="none"
                        stroke="url(#gaugeGradient)"
                        strokeWidth="16"
                        strokeLinecap="round"
                        strokeDasharray={`${filledArc} ${circumference}`}
                        className="transition-all duration-100"
                    />
                    {/* Tick marks */}
                    {[0, 25, 50, 75, 100].map(tick => {
                        const tickAngle = (tick / 100) * 180 - 180
                        const rad = (tickAngle * Math.PI) / 180
                        const x1 = 130 + 100 * Math.cos(rad)
                        const y1 = 130 + 100 * Math.sin(rad)
                        const x2 = 130 + 110 * Math.cos(rad)
                        const y2 = 130 + 110 * Math.sin(rad)
                        const tx = 130 + 88 * Math.cos(rad)
                        const ty = 130 + 88 * Math.sin(rad)
                        return (
                            <g key={tick}>
                                <line x1={x1} y1={y1} x2={x2} y2={y2} stroke="rgba(255,255,255,0.2)" strokeWidth="2" />
                                <text x={tx} y={ty} textAnchor="middle" dominantBaseline="middle" fill="rgba(255,255,255,0.3)" fontSize="10" fontFamily="Inter">
                                    {tick}
                                </text>
                            </g>
                        )
                    })}
                    {/* Needle */}
                    <g transform={`rotate(${angle}, 130, 130)`}>
                        <line x1="130" y1="130" x2="130" y2="25" stroke="white" strokeWidth="3" strokeLinecap="round" className="drop-shadow-lg" />
                        <circle cx="130" cy="130" r="8" fill="white" className="drop-shadow-lg" />
                        <circle cx="130" cy="130" r="4" fill="#0f172a" />
                    </g>
                </svg>
            </div>

            {/* Score Display */}
            <div className="text-center mt-4 space-y-2">
                <div className={`text-5xl font-display font-bold ${colors.text}`}>
                    {animatedScore.toFixed(1)}%
                </div>
                <span className={colors.badge}>{riskLabel}</span>
            </div>

            {/* Risk Description */}
            <p className="text-xs text-gray-500 text-center mt-4 max-w-xs">
                {riskScore < 30 && "Low probability of cardiac event. Maintain healthy lifestyle and schedule regular check-ups."}
                {riskScore >= 30 && riskScore < 60 && "Moderate risk detected. Lifestyle modifications strongly recommended. Consult a cardiologist."}
                {riskScore >= 60 && "High risk! Immediate medical consultation recommended. Review the AI Doctor tab for ICMR/CSI guidelines."}
            </p>
        </div>
    )
}
