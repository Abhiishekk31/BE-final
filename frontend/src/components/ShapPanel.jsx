export default function ShapPanel({ shapImage }) {
    if (!shapImage) return null

    return (
        <div className="glass-card p-6 animate-[slideUp_0.5s_ease-out]">
            <div className="flex items-center gap-3 mb-4">
                <div className="w-8 h-8 rounded-lg bg-accent-600/20 flex items-center justify-center">
                    <span className="text-accent-400">🧠</span>
                </div>
                <div>
                    <h3 className="section-title text-xl">Why this prediction?</h3>
                    <p className="text-xs text-gray-500">SHAP (SHapley Additive exPlanations) Waterfall Chart</p>
                </div>
            </div>

            <div className="bg-white rounded-xl p-2 overflow-hidden">
                <img
                    src={`data:image/png;base64,${shapImage}`}
                    alt="SHAP Waterfall Plot showing individual feature contributions to heart attack risk prediction"
                    className="w-full h-auto"
                />
            </div>

            <div className="mt-4 p-4 bg-blue-500/5 border border-blue-500/10 rounded-xl">
                <h4 className="text-sm font-semibold text-blue-400 mb-2">📖 How to read this chart</h4>
                <ul className="text-xs text-gray-400 space-y-1">
                    <li>• <span className="text-red-400">Red bars</span> push the risk score <strong className="text-red-400">higher</strong> (increase risk)</li>
                    <li>• <span className="text-blue-400">Blue bars</span> push the risk score <strong className="text-blue-400">lower</strong> (decrease risk)</li>
                    <li>• Longer bars indicate stronger influence on the prediction</li>
                    <li>• The final f(x) value on the right is the model's output for this patient</li>
                </ul>
            </div>
        </div>
    )
}
