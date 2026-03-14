import { useState } from 'react'
import InputForm from './components/InputForm'
import RiskGauge from './components/RiskGauge'
import ShapPanel from './components/ShapPanel'
import DoctorChat from './components/DoctorChat'

const API_BASE = ''  // Uses Vite proxy

function App() {
    const [prediction, setPrediction] = useState(null)
    const [lastInput, setLastInput] = useState(null)
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState(null)
    const [activeTab, setActiveTab] = useState('form') // 'form' | 'results' | 'chat'

    const handlePredict = async (formData) => {
        setLoading(true)
        setError(null)
        setLastInput(formData)
        try {
            const response = await fetch(`${API_BASE}/predict`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(formData),
            })
            if (!response.ok) {
                const err = await response.json()
                throw new Error(err.detail || 'Prediction failed')
            }
            const data = await response.json()
            setPrediction(data)
            setActiveTab('results')
        } catch (err) {
            setError(err.message)
        } finally {
            setLoading(false)
        }
    }

    const handleDownloadReport = async () => {
        if (!prediction || !lastInput) return
        setLoading(true)
        try {
            const response = await fetch(`${API_BASE}/report`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    patient_data: lastInput,
                    prediction_results: prediction
                }),
            })
            if (!response.ok) throw new Error('Failed to generate report')

            const blob = await response.blob()
            const url = window.URL.createObjectURL(blob)
            const a = document.createElement('a')
            a.href = url
            a.download = `Clinical_Report_${new Date().toISOString().split('T')[0]}.pdf`
            document.body.appendChild(a)
            a.click()
            a.remove()
        } catch (err) {
            setError(err.message)
        } finally {
            setLoading(false)
        }
    }

    const tabs = [
        { id: 'form', label: '📋 Health Vitals', icon: '📋' },
        { id: 'results', label: '📊 Results', icon: '📊', disabled: !prediction },
    ]

    return (
        <div className="min-h-screen">
            {/* Header */}
            <header className="border-b border-white/5">
                <div className="max-w-[1600px] mx-auto px-4 sm:px-6 lg:px-8 py-4">
                    <div className="flex items-center justify-between">
                        <div className="flex items-center gap-3">
                            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-red-500 to-red-700 flex items-center justify-center shadow-lg shadow-red-500/25">
                                <svg className="w-6 h-6 text-white" fill="currentColor" viewBox="0 0 24 24">
                                    <path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z" />
                                </svg>
                            </div>
                            <div>
                                <h1 className="font-display text-xl font-bold text-white">Clinical DSS</h1>
                                <p className="text-xs text-gray-500">Heart Attack Risk Predictor • Indian Demographic</p>
                            </div>
                        </div>
                        <div className="flex items-center gap-2">
                            <span className="text-xs text-gray-600">Powered by</span>
                            <span className="text-xs font-semibold text-primary-400">XGBoost + SHAP + RAG</span>
                        </div>
                    </div>
                </div>
            </header>

            {/* Main Content Grid */}
            <main className="max-w-[1600px] mx-auto px-4 sm:px-6 lg:px-8 py-8">
                {/* Error Toast */}
                {error && (
                    <div className="mb-6 p-4 bg-red-500/10 border border-red-500/20 rounded-xl flex items-center gap-3 animate-[slideUp_0.3s_ease-out]">
                        <span className="text-red-400 text-lg">⚠️</span>
                        <p className="text-red-300 text-sm">{error}</p>
                        <button onClick={() => setError(null)} className="ml-auto text-red-400 hover:text-red-300">✕</button>
                    </div>
                )}

                <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
                    {/* Left Column: Form and Results */}
                    <div className="lg:col-span-8 space-y-6">
                        {/* Navigation Tabs (for Left Column) */}
                        <nav className="mb-6 flex gap-1 bg-white/[0.02] p-1 rounded-xl border border-white/5 w-fit">
                            {tabs.map((tab) => (
                                <button
                                    key={tab.id}
                                    onClick={() => !tab.disabled && setActiveTab(tab.id)}
                                    disabled={tab.disabled}
                                    className={`
                                        px-5 py-2 rounded-lg text-sm font-medium transition-all duration-200
                                        ${activeTab === tab.id
                                            ? 'bg-primary-500/20 text-primary-400 border border-primary-500/30 shadow-lg shadow-primary-500/10'
                                            : tab.disabled
                                                ? 'text-gray-600 cursor-not-allowed'
                                                : 'text-gray-400 hover:text-white hover:bg-white/5'
                                        }
                                    `}
                                >
                                    {tab.label}
                                </button>
                            ))}
                        </nav>

                        <div className="animate-[fadeIn_0.3s_ease-out]">
                            {activeTab === 'form' && (
                                <InputForm onSubmit={handlePredict} loading={loading} />
                            )}

                            {activeTab === 'results' && prediction && (
                                <div className="space-y-8">
                                    {/* Risk Score + Gauge */}
                                    <div className="grid grid-cols-1 xl:grid-cols-2 gap-8">
                                        <div className="space-y-6">
                                            <RiskGauge
                                                riskScore={prediction.risk_score}
                                                riskLabel={prediction.risk_label}
                                            />
                                            <button
                                                onClick={handleDownloadReport}
                                                disabled={loading}
                                                className="w-full flex items-center justify-center gap-3 px-6 py-4 bg-white/5 hover:bg-white/10 border border-white/10 rounded-2xl text-white font-medium transition-all group active:scale-[0.98]"
                                            >
                                                <span className="text-xl group-hover:scale-110 transition-transform">📄</span>
                                                {loading ? 'Generating PDF...' : 'Download Full Clinical Report (PDF)'}
                                            </button>
                                        </div>
                                        <div className="glass-card p-6">
                                            <h3 className="section-title mb-4 text-white">Feature Impact Summary</h3>
                                            <div className="space-y-3">
                                                {Object.entries(prediction.feature_importances)
                                                    .sort(([, a], [, b]) => Math.abs(b) - Math.abs(a))
                                                    .map(([feature, value]) => (
                                                        <div key={feature} className="flex items-center gap-3">
                                                            <span className="text-sm text-gray-400 w-36 shrink-0">{feature}</span>
                                                            <div className="flex-1 h-2 bg-white/5 rounded-full overflow-hidden">
                                                                <div
                                                                    className={`h-full rounded-full transition-all duration-700 ${value > 0 ? 'bg-gradient-to-r from-red-600 to-red-400' : 'bg-gradient-to-r from-green-600 to-green-400'
                                                                        }`}
                                                                    style={{ width: `${Math.min(Math.abs(value) * 200, 100)}%` }}
                                                                />
                                                            </div>
                                                            <span className={`text-xs font-mono w-16 text-right ${value > 0 ? 'text-red-400' : 'text-green-400'}`}>
                                                                {value > 0 ? '+' : ''}{value.toFixed(3)}
                                                            </span>
                                                        </div>
                                                    ))}
                                            </div>
                                        </div>
                                    </div>

                                    {/* SHAP Waterfall */}
                                    <ShapPanel shapImage={prediction.shap_image} />
                                </div>
                            )}
                        </div>
                    </div>

                    {/* Right Column: Always-visible AI Doctor */}
                    <div className="lg:col-span-4 sticky top-8">
                        <DoctorChat riskData={prediction} apiBase={API_BASE} />
                    </div>
                </div>
            </main>

            {/* Footer */}
            <footer className="border-t border-white/5 mt-12">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
                    <p className="text-center text-xs text-gray-600">
                        ⚕️ This is an AI-powered decision support tool. It is <strong className="text-gray-500">not a substitute</strong> for professional medical advice.
                        Always consult a qualified cardiologist. • Based on ICMR & CSI Guidelines
                    </p>
                </div>
            </footer>
        </div>
    )
}

export default App
