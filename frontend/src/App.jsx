import { useState, useEffect, useCallback } from 'react'
import axios from 'axios'

const API = 'http://localhost:8000'

const STATUS_COLORS = {
    pending: { bg: '#FEF3C7', text: '#92400E', dot: '#F59E0B' },
    approved: { bg: '#D1FAE5', text: '#065F46', dot: '#10B981' },
    rejected: { bg: '#FEE2E2', text: '#991B1B', dot: '#EF4444' },
}

function Badge({ status }) {
    const c = STATUS_COLORS[status] || STATUS_COLORS.pending
    return (
        <span style={{
            display: 'inline-flex', alignItems: 'center', gap: 6,
            padding: '3px 10px', borderRadius: 20, fontSize: 12, fontWeight: 600,
            background: c.bg, color: c.text
        }}>
            <span style={{ width: 7, height: 7, borderRadius: '50%', background: c.dot }} />
            {status.charAt(0).toUpperCase() + status.slice(1)}
        </span>
    )
}

const HEAT_COLORS = {
    HOT: { bg: '#FEE2E2', text: '#991B1B', dot: '#EF4444' },
    WARM: { bg: '#FEF3C7', text: '#92400E', dot: '#F59E0B' },
    WATCH: { bg: '#DBEAFE', text: '#1E40AF', dot: '#3B82F6' },
    PASS: { bg: '#F1F5F9', text: '#475569', dot: '#94A3B8' },
}

function HeatBadge({ heat }) {
    if (!heat) return null
    const c = HEAT_COLORS[heat] || HEAT_COLORS.WATCH
    return (
        <span style={{
            display: 'inline-flex', alignItems: 'center', gap: 5,
            padding: '3px 8px', borderRadius: 20, fontSize: 11, fontWeight: 700,
            background: c.bg, color: c.text
        }}>
            <span style={{ width: 6, height: 6, borderRadius: '50%', background: c.dot }} />
            {heat}
        </span>
    )
}

function UploadZone({ onUpload, uploading }) {
    const [drag, setDrag] = useState(false)

    const handleFile = async (file) => {
        if (!file || !file.name.endsWith('.csv')) {
            alert('Please upload a CSV file')
            return
        }
        const form = new FormData()
        form.append('file', file)
        try {
            const res = await axios.post(`${API}/upload`, form)
            onUpload(res.data)
        } catch (e) {
            alert('Upload failed: ' + (e.response?.data?.detail || e.message))
        }
    }

    return (
        <div
            onDragOver={e => { e.preventDefault(); setDrag(true) }}
            onDragLeave={() => setDrag(false)}
            onDrop={e => { e.preventDefault(); setDrag(false); handleFile(e.dataTransfer.files[0]) }}
            style={{
                border: `2px dashed ${drag ? '#2563EB' : '#CBD5E1'}`,
                borderRadius: 12, padding: '36px 24px', textAlign: 'center',
                background: drag ? '#EFF6FF' : '#F8FAFC', cursor: 'pointer',
                transition: 'all 0.2s'
            }}
            onClick={() => document.getElementById('csv-input').click()}
        >
            <input id="csv-input" type="file" accept=".csv" style={{ display: 'none' }}
                onChange={e => handleFile(e.target.files[0])} />
            <div style={{ fontSize: 32, marginBottom: 8 }}>📤</div>
            <p style={{ margin: 0, fontWeight: 600, color: '#1E293B' }}>
                {uploading ? 'Uploading...' : 'Drop CSV here or click to browse'}
            </p>
            <p style={{ margin: '4px 0 0', fontSize: 13, color: '#64748B' }}>
                Company Name, Industry, Website, Contact Name, Contact Title, Contact Email
            </p>
        </div>
    )
}

function LeadRow({ lead, selected, onClick }) {
    return (
        <tr
            onClick={onClick}
            style={{
                cursor: 'pointer',
                background: selected ? '#EFF6FF' : 'white',
                borderBottom: '1px solid #F1F5F9',
                transition: 'background 0.15s'
            }}
        >
            <td style={td}>{lead.company_name}</td>
            <td style={td}>{lead.industry}</td>
            <td style={td}><HeatBadge heat={lead.signal_heat} /></td>
            <td style={td}>{lead.contact_name}</td>
            <td style={td}>{lead.contact_title}</td>
            <td style={td}>
                <Badge status={lead.approval_status} />
            </td>
            <td style={td}>
                {lead.research_summary
                    ? <span style={{ color: '#10B981', fontWeight: 600, fontSize: 12 }}>✓ Ready</span>
                    : <span style={{ color: '#F59E0B', fontSize: 12 }}>⏳ Processing</span>}
            </td>
        </tr>
    )
}

const td = { padding: '12px 16px', fontSize: 14, color: '#334155' }
const th = { padding: '10px 16px', fontSize: 12, fontWeight: 700, color: '#64748B', textTransform: 'uppercase', letterSpacing: '0.05em', background: '#F8FAFC', textAlign: 'left' }

function LeadDetail({ lead, onUpdate }) {
    const [status, setStatus] = useState(lead.approval_status)
    const [touch1Subject, setTouch1Subject] = useState(lead.email_touch1_subject || '')
    const [touch1Body, setTouch1Body] = useState(lead.email_touch1_body || '')
    const [touch2Subject, setTouch2Subject] = useState(lead.email_touch2_subject || '')
    const [touch2Body, setTouch2Body] = useState(lead.email_touch2_body || '')
    const [touch3Subject, setTouch3Subject] = useState(lead.email_touch3_subject || '')
    const [touch3Body, setTouch3Body] = useState(lead.email_touch3_body || '')
    const [touch4Subject, setTouch4Subject] = useState(lead.email_touch4_subject || '')
    const [touch4Body, setTouch4Body] = useState(lead.email_touch4_body || '')
    const [notes, setNotes] = useState(lead.notes || '')
    const [saving, setSaving] = useState(false)
    const [tab, setTab] = useState('research')

    useEffect(() => {
        setStatus(lead.approval_status)
        setTouch1Subject(lead.email_touch1_subject || '')
        setTouch1Body(lead.email_touch1_body || '')
        setTouch2Subject(lead.email_touch2_subject || '')
        setTouch2Body(lead.email_touch2_body || '')
        setTouch3Subject(lead.email_touch3_subject || '')
        setTouch3Body(lead.email_touch3_body || '')
        setTouch4Subject(lead.email_touch4_subject || '')
        setTouch4Body(lead.email_touch4_body || '')
        setNotes(lead.notes || '')
        setTab('research')
    }, [lead.id])

    const save = async (newStatus) => {
        setSaving(true)
        try {
            await axios.put(`${API}/leads/${lead.id}/approve`, {
                approval_status: newStatus || status,
                email_touch1_subject: touch1Subject,
                email_touch1_body: touch1Body,
                email_touch2_subject: touch2Subject,
                email_touch2_body: touch2Body,
                email_touch3_subject: touch3Subject,
                email_touch3_body: touch3Body,
                email_touch4_subject: touch4Subject,
                email_touch4_body: touch4Body,
                notes,
            })
            setStatus(newStatus || status)
            onUpdate()
        } catch (e) {
            alert('Save failed')
        }
        setSaving(false)
    }

    const tabs = ['research', 'opportunity', 'email']
    const tabLabel = { research: 'Research', opportunity: 'Opportunity', email: 'Email Draft' }

    const TOUCH_META = [
        { setSubject: setTouch1Subject, setBody: setTouch1Body, label: 'Touch 1 — Day 0 · Signal-led' },
        { setSubject: setTouch2Subject, setBody: setTouch2Body, label: 'Touch 2 — Day 3 · Proof' },
        { setSubject: setTouch3Subject, setBody: setTouch3Body, label: 'Touch 3 — Day 8 · Scoped project' },
        { setSubject: setTouch4Subject, setBody: setTouch4Body, label: 'Touch 4 — Day 14 · Breakup' },
    ]
    const TOUCH_SUBJECTS = [touch1Subject, touch2Subject, touch3Subject, touch4Subject]
    const TOUCH_BODIES = [touch1Body, touch2Body, touch3Body, touch4Body]

    if (!lead.research_summary) {
        return (
            <div style={{ padding: 32, textAlign: 'center', color: '#64748B' }}>
                <div style={{ fontSize: 40, marginBottom: 12 }}>⏳</div>
                <p style={{ fontWeight: 600 }}>Pipeline running for {lead.company_name}</p>
                <p style={{ fontSize: 13 }}>Research → Opportunity → Email generation in progress</p>
            </div>
        )
    }

    return (
        <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
            {/* Header */}
            <div style={{ padding: '20px 24px', borderBottom: '1px solid #E2E8F0' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                    <div>
                        <h2 style={{ margin: 0, fontSize: 18, fontWeight: 700, color: '#0F172A' }}>{lead.company_name}</h2>
                        <div style={{ fontSize: 12, color: '#64748B', marginTop: 6, display: 'flex', gap: 8, alignItems: 'center' }}>
                            <HeatBadge heat={lead.signal_heat} />
                            <span>{lead.signal_type}</span>
                        </div>
                        <p style={{ margin: '4px 0 0', fontSize: 13, color: '#64748B' }}>
                            {lead.contact_name} · {lead.contact_title} · {lead.contact_email}
                        </p>
                    </div>
                    <Badge status={status} />
                </div>
            </div>

            {/* Tabs */}
            <div style={{ display: 'flex', borderBottom: '1px solid #E2E8F0', padding: '0 24px' }}>
                {tabs.map(t => (
                    <button key={t} onClick={() => setTab(t)} style={{
                        border: 'none', background: 'none', padding: '12px 16px', cursor: 'pointer',
                        fontSize: 13, fontWeight: 600, color: tab === t ? '#2563EB' : '#64748B',
                        borderBottom: tab === t ? '2px solid #2563EB' : '2px solid transparent',
                        marginBottom: -1
                    }}>{tabLabel[t]}</button>
                ))}
            </div>

            {/* Tab content */}
            <div style={{ flex: 1, overflowY: 'auto', padding: 24 }}>
                {tab === 'research' && (
                    <pre style={{ margin: 0, fontSize: 13, lineHeight: 1.7, color: '#334155', whiteSpace: 'pre-wrap', fontFamily: 'inherit' }}>
                        {lead.research_summary}
                    </pre>
                )}

                {tab === 'opportunity' && (
                    <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
                        {[
                            ['Most Relevant Opportunity', lead.opportunity],
                            ['Reasoning', lead.opportunity_reasoning],
                            ['Potential Business Outcome', lead.business_outcome],
                            ['Suggested Pilot', lead.suggested_pilot],
                            ['Target Stakeholder', lead.target_stakeholder],
                        ].map(([label, value]) => (
                            <div key={label}>
                                <div style={{ fontSize: 11, fontWeight: 700, color: '#94A3B8', textTransform: 'uppercase', letterSpacing: '0.08em', marginBottom: 4 }}>{label}</div>
                                <div style={{ fontSize: 14, color: '#1E293B', lineHeight: 1.6 }}>{value || '—'}</div>
                            </div>
                        ))}
                    </div>
                )}

                {tab === 'email' && (
                    <div style={{ display: 'flex', flexDirection: 'column', gap: 0 }}>
                        {TOUCH_META.map((t, i) => (
                            <div key={i}>
                                {i > 0 && <div style={{ height: 1, background: '#E2E8F0', margin: '20px 0' }} />}
                                <div style={{ fontSize: 11, fontWeight: 700, color: '#94A3B8', textTransform: 'uppercase', letterSpacing: '0.08em', marginBottom: 10, fontFamily: 'monospace' }}>
                                    {t.label}
                                </div>
                                <div style={{ marginBottom: 10 }}>
                                    <label style={{ fontSize: 11, fontWeight: 700, color: '#94A3B8', textTransform: 'uppercase', letterSpacing: '0.08em', display: 'block', marginBottom: 6 }}>Subject</label>
                                    <input
                                        value={TOUCH_SUBJECTS[i]}
                                        onChange={e => t.setSubject(e.target.value)}
                                        style={{ width: '100%', padding: '10px 12px', border: '1px solid #CBD5E1', borderRadius: 8, fontSize: 14, boxSizing: 'border-box' }}
                                    />
                                </div>
                                <div>
                                    <label style={{ fontSize: 11, fontWeight: 700, color: '#94A3B8', textTransform: 'uppercase', letterSpacing: '0.08em', display: 'block', marginBottom: 6 }}>Body</label>
                                    <textarea
                                        value={TOUCH_BODIES[i]}
                                        onChange={e => t.setBody(e.target.value)}
                                        rows={10}
                                        style={{ width: '100%', padding: '10px 12px', border: '1px solid #CBD5E1', borderRadius: 8, fontSize: 14, lineHeight: 1.7, boxSizing: 'border-box', resize: 'vertical' }}
                                    />
                                </div>
                            </div>
                        ))}
                        <div style={{ height: 1, background: '#E2E8F0', margin: '20px 0' }} />
                        <div>
                            <label style={{ fontSize: 11, fontWeight: 700, color: '#94A3B8', textTransform: 'uppercase', letterSpacing: '0.08em', display: 'block', marginBottom: 6 }}>Internal Notes</label>
                            <textarea
                                value={notes}
                                onChange={e => setNotes(e.target.value)}
                                rows={3}
                                placeholder="Optional notes for Rajat..."
                                style={{ width: '100%', padding: '10px 12px', border: '1px solid #CBD5E1', borderRadius: 8, fontSize: 14, boxSizing: 'border-box', resize: 'vertical' }}
                            />
                        </div>
                    </div>
                )}
            </div>

            {/* Actions */}
            <div style={{ padding: '16px 24px', borderTop: '1px solid #E2E8F0', display: 'flex', gap: 10 }}>
                <button onClick={() => save('approved')} disabled={saving} style={{
                    flex: 1, padding: '10px 0', background: '#16A34A', color: 'white',
                    border: 'none', borderRadius: 8, fontWeight: 700, fontSize: 14, cursor: 'pointer'
                }}>
                    ✓ Approve & Save
                </button>
                <button onClick={() => save('rejected')} disabled={saving} style={{
                    padding: '10px 20px', background: 'white', color: '#DC2626',
                    border: '1px solid #DC2626', borderRadius: 8, fontWeight: 700, fontSize: 14, cursor: 'pointer'
                }}>
                    ✕ Reject
                </button>
                <button onClick={() => save()} disabled={saving} style={{
                    padding: '10px 20px', background: 'white', color: '#475569',
                    border: '1px solid #CBD5E1', borderRadius: 8, fontWeight: 700, fontSize: 14, cursor: 'pointer'
                }}>
                    💾 Save
                </button>
            </div>
        </div>
    )
}

export default function App() {
    const [leads, setLeads] = useState([])
    const [selected, setSelected] = useState(null)
    const [uploading, setUploading] = useState(false)
    const [view, setView] = useState('dashboard') // dashboard | detail
    const [filter, setFilter] = useState('all')
    const [loading, setLoading] = useState(true)

    const fetchLeads = useCallback(async () => {
        try {
            const res = await axios.get(`${API}/leads`)
            setLeads(res.data)
        } catch (e) {
            console.error('Could not fetch leads:', e.message)
        }
        setLoading(false)
    }, [])

    useEffect(() => {
        fetchLeads()
        const interval = setInterval(fetchLeads, 5000) // poll for pipeline updates
        return () => clearInterval(interval)
    }, [fetchLeads])

    const handleUpload = async (data) => {
        setUploading(false)
        fetchLeads()
    }

    const filtered = leads.filter(l => filter === 'all' || l.approval_status === filter)

    const stats = {
        total: leads.length,
        pending: leads.filter(l => l.approval_status === 'pending').length,
        approved: leads.filter(l => l.approval_status === 'approved').length,
        rejected: leads.filter(l => l.approval_status === 'rejected').length,
    }

    const selectedLead = selected ? leads.find(l => l.id === selected) : null

    return (
        <div style={{ minHeight: '100vh', background: '#F8FAFC', fontFamily: 'system-ui, -apple-system, sans-serif' }}>
            {/* Top nav */}
            <nav style={{ background: 'white', borderBottom: '1px solid #E2E8F0', padding: '0 24px', display: 'flex', alignItems: 'center', height: 56, position: 'sticky', top: 0, zIndex: 100 }}>
                <div style={{ fontWeight: 800, fontSize: 16, color: '#0F172A', letterSpacing: '-0.01em' }}>
                    XARKA <span style={{ color: '#2563EB' }}>Outbound</span>
                </div>
                <div style={{ marginLeft: 'auto', display: 'flex', gap: 16, fontSize: 13, color: '#64748B' }}>
                    <span>{stats.total} total</span>
                    <span style={{ color: '#F59E0B' }}>· {stats.pending} pending</span>
                    <span style={{ color: '#10B981' }}>· {stats.approved} approved</span>
                </div>
            </nav>

            <div style={{ maxWidth: 1400, margin: '0 auto', padding: 24 }}>
                {/* Upload */}
                <div style={{ marginBottom: 24 }}>
                    <UploadZone onUpload={handleUpload} uploading={uploading} />
                </div>

                {/* Main content */}
                <div style={{ display: 'flex', gap: 20, height: 'calc(100vh - 240px)' }}>
                    {/* Left: Leads table */}
                    <div style={{ flex: '1 1 60%', background: 'white', borderRadius: 12, border: '1px solid #E2E8F0', overflow: 'hidden', display: 'flex', flexDirection: 'column' }}>
                        {/* Filter bar */}
                        <div style={{ padding: '12px 16px', borderBottom: '1px solid #F1F5F9', display: 'flex', gap: 8 }}>
                            {['all', 'pending', 'approved', 'rejected'].map(f => (
                                <button key={f} onClick={() => setFilter(f)} style={{
                                    padding: '5px 14px', borderRadius: 20, border: 'none', cursor: 'pointer',
                                    fontSize: 13, fontWeight: 600,
                                    background: filter === f ? '#2563EB' : '#F1F5F9',
                                    color: filter === f ? 'white' : '#475569',
                                }}>
                                    {f.charAt(0).toUpperCase() + f.slice(1)}
                                </button>
                            ))}
                            <span style={{ marginLeft: 'auto', fontSize: 13, color: '#94A3B8', alignSelf: 'center' }}>
                                {filtered.length} lead{filtered.length !== 1 ? 's' : ''}
                            </span>
                        </div>

                        {/* Table */}
                        <div style={{ overflowY: 'auto', flex: 1 }}>
                            {loading ? (
                                <div style={{ padding: 40, textAlign: 'center', color: '#94A3B8' }}>Loading leads...</div>
                            ) : filtered.length === 0 ? (
                                <div style={{ padding: 60, textAlign: 'center', color: '#94A3B8' }}>
                                    <div style={{ fontSize: 36, marginBottom: 12 }}>📭</div>
                                    <p style={{ fontWeight: 600, margin: 0 }}>No leads yet</p>
                                    <p style={{ margin: '4px 0 0', fontSize: 13 }}>Upload a CSV to get started</p>
                                </div>
                            ) : (
                                <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                                    <thead>
                                        <tr>
                                            {['Company', 'Industry', 'Signal', 'Contact', 'Title', 'Status', 'Pipeline'].map(h => (
                                                <th key={h} style={th}>{h}</th>
                                            ))}
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {filtered.map(lead => (
                                            <LeadRow
                                                key={lead.id}
                                                lead={lead}
                                                selected={selected === lead.id}
                                                onClick={() => setSelected(lead.id)}
                                            />
                                        ))}
                                    </tbody>
                                </table>
                            )}
                        </div>
                    </div>

                    {/* Right: Detail panel */}
                    <div style={{ flex: '1 1 40%', background: 'white', borderRadius: 12, border: '1px solid #E2E8F0', overflow: 'hidden', display: 'flex', flexDirection: 'column' }}>
                        {selectedLead ? (
                            <LeadDetail lead={selectedLead} onUpdate={fetchLeads} />
                        ) : (
                            <div style={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', color: '#94A3B8', padding: 40, textAlign: 'center' }}>
                                <div style={{ fontSize: 48, marginBottom: 16 }}>👆</div>
                                <p style={{ fontWeight: 600, margin: 0, color: '#475569' }}>Select a lead</p>
                                <p style={{ margin: '6px 0 0', fontSize: 13 }}>Click any row to review research, opportunity analysis, and the generated email</p>
                            </div>
                        )}
                    </div>
                </div>
            </div>
        </div>
    )
}