import { useState, useRef, useEffect } from 'react'

const SUGGESTED_QUESTIONS = [
    "What lifestyle changes should I make to reduce my risk?",
    "What medications are recommended for hypertension as per ICMR guidelines?",
    "What is the recommended diet for heart patients in India?",
    "What are the warning signs of a heart attack?",
    "What does the CSI recommend for cardiac rehabilitation?",
]

export default function DoctorChat({ riskData, apiBase }) {
    const [messages, setMessages] = useState([
        {
            role: 'assistant',
            content: riskData
                ? `👋 Hello! I'm your AI Clinical Advisor, grounded in **ICMR and CSI guidelines** for the Indian demographic.\n\nBased on your assessment:\n- **Risk Score**: ${riskData.risk_score}%\n- **Risk Level**: ${riskData.risk_label}\n\nI can answer questions about lifestyle modifications, medications, diet plans, and cardiac rehabilitation — all based on official Indian medical guidelines.`
                : `👋 Hello! I'm your AI Clinical Advisor, grounded in **ICMR and CSI guidelines** for the Indian demographic.\n\nI can answer questions about general heart health, preventive cardiology, diet, and exercise protocols. Since you haven't performed a risk assessment yet, I'll provide general guideline-based advice.\n\n⚕️ *Remember: Always consult your cardiologist for personalized medical advice.*`,
        }
    ])
    const [input, setInput] = useState('')
    const [loading, setLoading] = useState(false)
    const messagesEndRef = useRef(null)
    const inputRef = useRef(null)

    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
    }, [messages])

    const sendMessage = async (text) => {
        if (!text.trim() || loading) return

        const userMsg = { role: 'user', content: text.trim() }
        setMessages(prev => [...prev, userMsg])
        setInput('')
        setLoading(true)

        try {
            const response = await fetch(`${apiBase}/chat`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    message: text.trim(),
                    risk_data: riskData ? {
                        risk_score: riskData.risk_score,
                        risk_label: riskData.risk_label,
                        feature_importances: riskData.feature_importances,
                    } : null,
                }),
            })

            if (!response.ok) {
                const err = await response.json()
                throw new Error(err.detail || 'Chat failed')
            }

            const data = await response.json()
            setMessages(prev => [...prev, {
                role: 'assistant',
                content: data.answer,
                sources: data.sources,
            }])
        } catch (err) {
            setMessages(prev => [...prev, {
                role: 'assistant',
                content: `❌ Error: ${err.message}. Please try again.`,
            }])
        } finally {
            setLoading(false)
            inputRef.current?.focus()
        }
    }

    const handleSubmit = (e) => {
        e.preventDefault()
        sendMessage(input)
    }

    const formatMessage = (content) => {
        // Simple markdown-like formatting
        return content
            .replace(/\*\*(.*?)\*\*/g, '<strong class="text-white font-semibold">$1</strong>')
            .replace(/\*(.*?)\*/g, '<em class="text-gray-400">$1</em>')
            .replace(/\n/g, '<br/>')
    }

    return (
        <div className="glass-card flex flex-col" style={{ height: 'calc(100vh - 220px)', minHeight: '500px' }}>
            {/* Header */}
            <div className="p-4 border-b border-white/5 flex items-center gap-3">
                <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-emerald-500 to-teal-600 flex items-center justify-center shadow-lg shadow-emerald-500/20">
                    <span className="text-lg"></span>
                </div>
                <div>
                    <h3 className="font-display font-bold text-white">AI Doctor</h3>
                    <p className="text-xs text-gray-500">Grounded in ICMR & CSI Guidelines</p>
                </div>
                {riskData && (
                    <div className="ml-auto">
                        <span className={riskData.risk_label === 'High Risk' ? 'risk-badge-high' : riskData.risk_label === 'Moderate Risk' ? 'risk-badge-moderate' : 'risk-badge-low'}>
                            {riskData.risk_label} — {riskData.risk_score}%
                        </span>
                    </div>
                )}
            </div>

            {/* Messages */}
            <div className="flex-1 overflow-y-auto p-4 space-y-4">
                {messages.map((msg, i) => (
                    <div key={i} className={`chat-message flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                        <div className={`max-w-[80%] rounded-2xl px-4 py-3 ${msg.role === 'user'
                            ? 'bg-primary-600/30 border border-primary-500/20 text-white'
                            : 'bg-white/5 border border-white/5 text-gray-300'
                            }`}>
                            <div
                                className="text-sm leading-relaxed"
                                dangerouslySetInnerHTML={{ __html: formatMessage(msg.content) }}
                            />
                            {msg.sources && msg.sources.length > 0 && (
                                <div className="mt-2 flex flex-wrap gap-1">
                                    {msg.sources.map((src, j) => (
                                        <span key={j} className="text-[10px] px-2 py-0.5 rounded-full bg-white/5 text-gray-500">
                                            📄 {src}
                                        </span>
                                    ))}
                                </div>
                            )}
                        </div>
                    </div>
                ))}

                {loading && (
                    <div className="flex justify-start">
                        <div className="bg-white/5 border border-white/5 rounded-2xl px-4 py-3">
                            <div className="flex gap-1.5">
                                <span className="w-2 h-2 bg-gray-500 rounded-full loading-pulse" style={{ animationDelay: '0ms' }} />
                                <span className="w-2 h-2 bg-gray-500 rounded-full loading-pulse" style={{ animationDelay: '200ms' }} />
                                <span className="w-2 h-2 bg-gray-500 rounded-full loading-pulse" style={{ animationDelay: '400ms' }} />
                            </div>
                        </div>
                    </div>
                )}

                <div ref={messagesEndRef} />
            </div>

            {/* Suggested Questions */}
            {messages.length <= 1 && (
                <div className="px-4 py-3 border-t border-white/5">
                    <p className="text-xs text-gray-600 mb-2">Suggested questions:</p>
                    <div className="flex flex-wrap gap-2">
                        {SUGGESTED_QUESTIONS.map((q, i) => (
                            <button
                                key={i}
                                onClick={() => sendMessage(q)}
                                className="text-xs px-3 py-1.5 bg-white/5 border border-white/10 rounded-full text-gray-400 hover:text-white hover:bg-white/10 transition-all duration-200"
                            >
                                {q}
                            </button>
                        ))}
                    </div>
                </div>
            )}

            {/* Input */}
            <form onSubmit={handleSubmit} className="p-4 border-t border-white/5">
                <div className="flex gap-3">
                    <input
                        ref={inputRef}
                        type="text"
                        className="input-field flex-1"
                        placeholder="Ask about heart health, medications, diet plans..."
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        disabled={loading}
                    />
                    <button
                        type="submit"
                        disabled={loading || !input.trim()}
                        className="btn-primary px-6"
                    >
                        Send
                    </button>
                </div>
            </form>
        </div>
    )
}
