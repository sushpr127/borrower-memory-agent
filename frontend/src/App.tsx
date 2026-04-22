// @ts-nocheck
import { useEffect, useState } from "react";
import axios from "axios";
import { RadarChart, Radar, PolarGrid, PolarAngleAxis, BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Legend } from "recharts";

const API = "http://localhost:8000";

const RISK_COLORS = {
  low: "#22c55e",
  medium: "#f59e0b",
  high: "#ef4444",
  Low: "#22c55e",
  Medium: "#f59e0b",
  High: "#ef4444",
};

const TYPE_COLORS = {
  cooperative: "#6366f1",
  distressed: "#f59e0b",
  avoidant: "#ef4444",
  manipulative: "#dc2626",
  overwhelmed: "#8b5cf6",
  Distressed: "#f59e0b",
  Avoidant: "#ef4444",
  Manipulative: "#dc2626",
};

export default function App() {
  const [borrowers, setBorrowers] = useState([]);
  const [selected, setSelected] = useState(null);
  const [detail, setDetail] = useState(null);
  const [abResults, setAbResults] = useState(null);
  const [tab, setTab] = useState("borrowers");
  const [expandedConv, setExpandedConv] = useState(null);

  useEffect(() => {
    axios.get(`${API}/api/borrowers`).then(r => {
      setBorrowers(r.data);
      if (r.data.length > 0) setSelected(r.data[0]);
    });
    axios.get(`${API}/api/ab-results`).then(r => setAbResults(r.data));
  }, []);

  useEffect(() => {
    if (selected) {
      setExpandedConv(null);
      axios.get(`${API}/api/borrowers/${selected.id}`).then(r => setDetail(r.data));
    }
  }, [selected]);

  const radarData = selected ? [
    { metric: "Trust", value: selected.latest_trust_score },
    { metric: "Conversations", value: selected.total_conversations * 3 },
    { metric: "Promise Rate", value: (selected.promise_kept_rate || 0) * 10 },
    { metric: "Risk Score", value: selected.risk_flag === "low" ? 8 : selected.risk_flag === "medium" ? 5 : 2 },
    { metric: "Resolution", value: selected.latest_resolution === "full_commitment" ? 10 : selected.latest_resolution === "partial_commitment" ? 6 : 2 },
  ] : [];

  const abChartData = abResults?.per_borrower?.map((r) => ({
    name: r.borrower_name.split(" ")[0],
    Control: r.control.overall_score,
    Treatment: r.treatment.overall_score,
    Lift: r.lift.overall,
  })) || [];

  return (
    <div style={{ fontFamily: "Inter, sans-serif", background: "#0f172a", minHeight: "100vh", color: "#e2e8f0" }}>

      {/* Header */}
      <div style={{ background: "#1e293b", padding: "16px 32px", borderBottom: "1px solid #334155", display: "flex", alignItems: "center", gap: 12 }}>
        <div style={{ width: 36, height: 36, background: "linear-gradient(135deg, #6366f1, #8b5cf6)", borderRadius: 8, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 18 }}>🌊</div>
        <div>
          <div style={{ fontWeight: 700, fontSize: 18, color: "#f1f5f9" }}>Borrower Memory Agent</div>
          <div style={{ fontSize: 12, color: "#94a3b8" }}>Borrower Intelligence Dashboard</div>
        </div>
        <div style={{ marginLeft: "auto", display: "flex", gap: 8 }}>
          {["borrowers", "ab"].map(t => (
            <button key={t} onClick={() => setTab(t)} style={{
              padding: "6px 16px", borderRadius: 6, border: "none", cursor: "pointer", fontSize: 13, fontWeight: 500,
              background: tab === t ? "#6366f1" : "#334155", color: tab === t ? "white" : "#94a3b8"
            }}>
              {t === "borrowers" ? "Borrower Profiles" : "A/B Test Results"}
            </button>
          ))}
        </div>
      </div>

      {/* Borrowers Tab */}
      {tab === "borrowers" && (
        <div style={{ display: "flex", height: "calc(100vh - 69px)" }}>

          {/* Sidebar */}
          <div style={{ width: 280, background: "#1e293b", borderRight: "1px solid #334155", overflowY: "auto", padding: 16 }}>
            <div style={{ fontSize: 11, fontWeight: 600, color: "#64748b", textTransform: "uppercase", letterSpacing: 1, marginBottom: 12 }}>
              {borrowers.length} Borrowers
            </div>
            {borrowers.map(b => (
              <div key={b.id} onClick={() => setSelected(b)} style={{
                padding: "12px 14px", borderRadius: 8, cursor: "pointer", marginBottom: 6,
                background: selected?.id === b.id ? "#334155" : "transparent",
                border: `1px solid ${selected?.id === b.id ? "#6366f1" : "transparent"}`,
                transition: "all 0.15s"
              }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                  <div style={{ fontWeight: 600, fontSize: 14, color: "#f1f5f9" }}>{b.name}</div>
                  <div style={{
                    fontSize: 10, fontWeight: 600, padding: "2px 8px", borderRadius: 99,
                    background: (RISK_COLORS[b.risk_flag] || "#f59e0b") + "22",
                    color: RISK_COLORS[b.risk_flag] || "#f59e0b"
                  }}>
                    {b.risk_flag?.toUpperCase()}
                  </div>
                </div>
                <div style={{ fontSize: 12, color: "#64748b", marginTop: 4 }}>
                  ₹{b.loan_amount?.toLocaleString()} · {b.missed_emis} missed EMIs
                </div>
                <div style={{ fontSize: 11, color: TYPE_COLORS[b.borrower_type] || "#94a3b8", marginTop: 2, textTransform: "capitalize" }}>
                  {b.borrower_type}
                </div>
              </div>
            ))}
          </div>

          {/* Main content */}
          {selected && detail && (
            <div style={{ flex: 1, overflowY: "auto", padding: 28 }}>

              {/* Top stats */}
              <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 16, marginBottom: 24 }}>
                {[
                  { label: "Trust Score", value: `${selected.latest_trust_score}/10`, color: "#6366f1" },
                  { label: "Conversations", value: selected.total_conversations, color: "#8b5cf6" },
                  { label: "Risk Level", value: selected.risk_flag?.toUpperCase(), color: RISK_COLORS[selected.risk_flag] || "#f59e0b" },
                  { label: "Latest Resolution", value: selected.latest_resolution?.replace(/_/g, " "), color: "#22c55e" },
                ].map(s => (
                  <div key={s.label} style={{ background: "#1e293b", borderRadius: 10, padding: "16px 20px", border: "1px solid #334155" }}>
                    <div style={{ fontSize: 11, color: "#64748b", textTransform: "uppercase", letterSpacing: 0.5 }}>{s.label}</div>
                    <div style={{ fontSize: 22, fontWeight: 700, color: s.color, marginTop: 4 }}>{s.value}</div>
                  </div>
                ))}
              </div>

              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 20, marginBottom: 24 }}>

                {/* Radar chart */}
                <div style={{ background: "#1e293b", borderRadius: 10, padding: 20, border: "1px solid #334155" }}>
                  <div style={{ fontWeight: 600, fontSize: 14, color: "#f1f5f9", marginBottom: 16 }}>Borrower Profile Radar</div>
                  <ResponsiveContainer width="100%" height={220}>
                    <RadarChart data={radarData}>
                      <PolarGrid stroke="#334155" />
                      <PolarAngleAxis dataKey="metric" tick={{ fill: "#94a3b8", fontSize: 11 }} />
                      <Radar dataKey="value" stroke="#6366f1" fill="#6366f1" fillOpacity={0.3} />
                    </RadarChart>
                  </ResponsiveContainer>
                </div>

                {/* Memory graph profile */}
                <div style={{ background: "#1e293b", borderRadius: 10, padding: 20, border: "1px solid #334155" }}>
                  <div style={{ fontWeight: 600, fontSize: 14, color: "#f1f5f9", marginBottom: 16 }}>Memory Graph Profile</div>
                  {[
                    { label: "Borrower Type", value: detail.profile?.borrower_type },
                    { label: "Behavior Pattern", value: detail.profile?.behavior_pattern },
                    { label: "Best Approach", value: detail.profile?.best_contact_approach },
                    { label: "Promise Kept Rate", value: `${((detail.profile?.promise_kept_rate || 0) * 100).toFixed(0)}%` },
                  ].map(f => (
                    <div key={f.label} style={{ marginBottom: 14 }}>
                      <div style={{ fontSize: 11, color: "#64748b", textTransform: "uppercase", letterSpacing: 0.5 }}>{f.label}</div>
                      <div style={{ fontSize: 13, color: "#e2e8f0", marginTop: 3, lineHeight: 1.5 }}>{f.value || "—"}</div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Conversation timeline */}
              <div style={{ background: "#1e293b", borderRadius: 10, padding: 20, border: "1px solid #334155" }}>
                <div style={{ fontWeight: 600, fontSize: 14, color: "#f1f5f9", marginBottom: 16 }}>
                  Conversation Timeline ({detail.conversations?.length} conversations)
                </div>

                {detail.conversations?.length === 0 && (
                  <div style={{ color: "#64748b", fontSize: 13 }}>No conversations yet</div>
                )}

                {[...detail.conversations].reverse().map((c, i) => (
                  <div key={i} style={{ display: "flex", gap: 16, marginBottom: 16 }}>

                    {/* Timeline dot and line */}
                    <div style={{ display: "flex", flexDirection: "column", alignItems: "center" }}>
                      <div style={{ width: 32, height: 32, borderRadius: "50%", background: "#6366f1", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 13, fontWeight: 700, flexShrink: 0 }}>
                        {i + 1}
                      </div>
                      {i < detail.conversations.length - 1 && (
                        <div style={{ width: 2, flex: 1, background: "#334155", marginTop: 4 }} />
                      )}
                    </div>

                    {/* Conversation card */}
                    <div
                      onClick={() => setExpandedConv(expandedConv === i ? null : i)}
                      style={{
                        flex: 1, background: "#0f172a", borderRadius: 8, padding: "14px 16px", marginBottom: 4,
                        cursor: "pointer", border: `1px solid ${expandedConv === i ? "#6366f1" : "#1e293b"}`,
                        transition: "all 0.15s"
                      }}
                    >
                      {/* Summary row — always visible */}
                      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
                        <div style={{ flex: 1 }}>
                          <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 8 }}>
                            <span style={{ fontSize: 11, padding: "2px 8px", borderRadius: 99, background: "#334155", color: "#94a3b8" }}>
                              Trust: {c.trust_score}/10
                            </span>
                            <span style={{ fontSize: 11, padding: "2px 8px", borderRadius: 99, background: (RISK_COLORS[c.risk_flag] || "#f59e0b") + "22", color: RISK_COLORS[c.risk_flag] || "#f59e0b" }}>
                              {c.risk_flag}
                            </span>
                            <span style={{ fontSize: 11, padding: "2px 8px", borderRadius: 99, background: "#1e293b", color: "#6366f1", border: "1px solid #6366f133" }}>
                              {c.resolution?.replace(/_/g, " ")}
                            </span>
                          </div>
                          <div style={{ fontSize: 12, color: "#94a3b8" }}>{c.emotional_journey}</div>
                          {c.messaging_that_worked && (
                            <div style={{ fontSize: 12, color: "#22c55e", marginTop: 4 }}>✓ {c.messaging_that_worked}</div>
                          )}
                        </div>
                        <div style={{ fontSize: 11, color: "#475569", marginLeft: 12, marginTop: 2, flexShrink: 0 }}>
                          {expandedConv === i ? "▲ collapse" : "▼ details"}
                        </div>
                      </div>

                      {/* Expanded detail */}
                      {expandedConv === i && (
                        <div style={{ marginTop: 16, borderTop: "1px solid #1e293b", paddingTop: 16 }}>

                          {/* Signal grid */}
                          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10, marginBottom: 16 }}>
                            {[
                              { label: "Primary Hardship", value: c.primary_hardship },
                              { label: "Language", value: c.language_preference },
                              { label: "Messaging That Failed", value: c.messaging_that_failed },
                              { label: "Best Contact Approach", value: c.best_contact_approach },
                            ].map(f => (
                              <div key={f.label} style={{ background: "#0a0f1a", borderRadius: 6, padding: "10px 12px" }}>
                                <div style={{ fontSize: 10, color: "#475569", textTransform: "uppercase", letterSpacing: 0.5, marginBottom: 4 }}>{f.label}</div>
                                <div style={{ fontSize: 12, color: "#cbd5e1", lineHeight: 1.5 }}>{f.value || "—"}</div>
                              </div>
                            ))}
                          </div>

                          {/* Objections */}
                          {c.objections_raised?.length > 0 && (
                            <div style={{ marginBottom: 14 }}>
                              <div style={{ fontSize: 10, color: "#475569", textTransform: "uppercase", letterSpacing: 0.5, marginBottom: 8 }}>Objections Raised</div>
                              <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                                {c.objections_raised.map((o, j) => (
                                  <span key={j} style={{ fontSize: 11, padding: "3px 10px", borderRadius: 99, background: "#ef444422", color: "#ef4444" }}>
                                    {o}
                                  </span>
                                ))}
                              </div>
                            </div>
                          )}

                          {/* Commitments */}
                          {c.commitments_made?.length > 0 && (
                            <div style={{ marginBottom: 14 }}>
                              <div style={{ fontSize: 10, color: "#475569", textTransform: "uppercase", letterSpacing: 0.5, marginBottom: 8 }}>Commitments Made</div>
                              <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                                {c.commitments_made.map((cm, j) => (
                                  <span key={j} style={{ fontSize: 11, padding: "3px 10px", borderRadius: 99, background: "#22c55e22", color: "#22c55e" }}>
                                    {cm}
                                  </span>
                                ))}
                              </div>
                            </div>
                          )}

                          {/* Transcript */}
                          <div>
                            <div style={{ fontSize: 10, color: "#475569", textTransform: "uppercase", letterSpacing: 0.5, marginBottom: 10 }}>
                              Conversation Transcript
                            </div>
                            <div style={{ background: "#0a0f1a", borderRadius: 8, padding: 16, maxHeight: 320, overflowY: "auto" }}>
                              {c.transcript ? (
                                c.transcript
                                  .split("\n")
                                  .filter(line => line.trim())
                                  .map((line, j) => {
                                    const isAgent = line.startsWith("AGENT:");
                                    const isBorrower = line.startsWith("BORROWER:");
                                    return (
                                      <div key={j} style={{ marginBottom: 12, display: "flex", gap: 10, alignItems: "flex-start" }}>
                                        <span style={{
                                          fontSize: 10, fontWeight: 700, minWidth: 58, paddingTop: 2,
                                          color: isAgent ? "#6366f1" : isBorrower ? "#f59e0b" : "#475569",
                                          textTransform: "uppercase", flexShrink: 0
                                        }}>
                                          {isAgent ? "Agent" : isBorrower ? "Borrower" : ""}
                                        </span>
                                        <span style={{ fontSize: 12, color: "#94a3b8", lineHeight: 1.7 }}>
                                          {line.replace("AGENT:", "").replace("BORROWER:", "").trim()}
                                        </span>
                                      </div>
                                    );
                                  })
                              ) : (
                                <div style={{ fontSize: 12, color: "#475569", fontStyle: "italic" }}>
                                  Transcript not stored. Re-run pipeline to capture transcripts in Neo4j.
                                </div>
                              )}
                            </div>
                          </div>

                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* A/B Test Tab */}
      {tab === "ab" && abResults && (
        <div style={{ padding: 28 }}>

          {/* Summary cards */}
          <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 16, marginBottom: 28 }}>
            {[
              { label: "Avg Overall Lift", value: `+${abResults.summary?.avg_overall_lift}`, color: "#22c55e" },
              { label: "Personalization Lift", value: `+${abResults.summary?.avg_personalization_lift}`, color: "#6366f1" },
              { label: "Resolution Lift", value: `+${abResults.summary?.avg_resolution_lift}`, color: "#8b5cf6" },
              { label: "Turns Faster", value: `${abResults.summary?.avg_turns_improvement}x`, color: "#f59e0b" },
            ].map(s => (
              <div key={s.label} style={{ background: "#1e293b", borderRadius: 10, padding: "20px 24px", border: "1px solid #334155" }}>
                <div style={{ fontSize: 11, color: "#64748b", textTransform: "uppercase", letterSpacing: 0.5 }}>{s.label}</div>
                <div style={{ fontSize: 32, fontWeight: 800, color: s.color, marginTop: 6 }}>{s.value}</div>
                <div style={{ fontSize: 11, color: "#475569", marginTop: 4 }}>Memory vs No Memory</div>
              </div>
            ))}
          </div>

          {/* Bar chart */}
          <div style={{ background: "#1e293b", borderRadius: 10, padding: 24, border: "1px solid #334155", marginBottom: 24 }}>
            <div style={{ fontWeight: 600, fontSize: 15, color: "#f1f5f9", marginBottom: 20 }}>
              Overall Score: Control vs Memory-Augmented
            </div>
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={abChartData} barGap={4}>
                <XAxis dataKey="name" tick={{ fill: "#94a3b8", fontSize: 12 }} />
                <YAxis domain={[0, 10]} tick={{ fill: "#94a3b8", fontSize: 12 }} />
                <Tooltip contentStyle={{ background: "#1e293b", border: "1px solid #334155", borderRadius: 8 }} />
                <Legend />
                <Bar dataKey="Control" fill="#475569" radius={[4, 4, 0, 0]} />
                <Bar dataKey="Treatment" fill="#6366f1" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>

          {/* Per borrower breakdown */}
          <div style={{ background: "#1e293b", borderRadius: 10, padding: 24, border: "1px solid #334155" }}>
            <div style={{ fontWeight: 600, fontSize: 15, color: "#f1f5f9", marginBottom: 20 }}>Per Borrower Breakdown</div>
            <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13 }}>
              <thead>
                <tr style={{ borderBottom: "1px solid #334155" }}>
                  {["Borrower", "Control Overall", "Treatment Overall", "Lift", "Personalization Lift", "Resolution Lift", "Turns Faster"].map(h => (
                    <th key={h} style={{ padding: "8px 12px", textAlign: "left", color: "#64748b", fontWeight: 500, fontSize: 11, textTransform: "uppercase" }}>{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {abResults.per_borrower?.map((r, i) => (
                  <tr key={i} style={{ borderBottom: "1px solid #0f172a" }}>
                    <td style={{ padding: "12px", color: "#f1f5f9", fontWeight: 500 }}>{r.borrower_name}</td>
                    <td style={{ padding: "12px", color: "#94a3b8" }}>{r.control.overall_score}</td>
                    <td style={{ padding: "12px", color: "#6366f1", fontWeight: 600 }}>{r.treatment.overall_score}</td>
                    <td style={{ padding: "12px", color: r.lift.overall > 0 ? "#22c55e" : "#ef4444", fontWeight: 600 }}>+{r.lift.overall}</td>
                    <td style={{ padding: "12px", color: r.lift.personalization > 0 ? "#22c55e" : "#94a3b8" }}>+{r.lift.personalization}</td>
                    <td style={{ padding: "12px", color: r.lift.resolution > 0 ? "#22c55e" : "#94a3b8" }}>+{r.lift.resolution}</td>
                    <td style={{ padding: "12px", color: r.lift.turns_improvement > 0 ? "#22c55e" : "#94a3b8" }}>{r.lift.turns_improvement} turns</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}