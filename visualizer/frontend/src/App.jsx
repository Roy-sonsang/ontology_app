import React, { useState, useCallback, useRef, useMemo, useEffect } from 'react';
import ForceGraph2D from 'react-force-graph-2d';
import { 
  Settings, 
  Database, 
  MessageSquare, 
  Play, 
  Plus, 
  Trash2, 
  Network,
  Cpu,
  ShieldCheck,
  Zap,
  Sun,
  Moon
} from 'lucide-react';
import axios from 'axios';

const API_BASE = "http://localhost:8000";

const INITIAL_ONTOLOGY = {
  node_labels: [
    { name: "Person", description: "Individuals" },
    { name: "Component", description: "Physical parts" },
    { name: "Symptom", description: "Problem signs" }
  ],
  relationship_types: [
    { name: "WORKS_ON", description: "Links person to component" },
    { name: "CAUSED_BY", description: "Links symptom to component" }
  ]
};

const COLORS = [
  '#4f46e5', '#06b6d4', '#f43f5e', '#10b981', '#f59e0b', 
  '#8b5cf6', '#ec4899', '#6366f1', '#14b8a6', '#f97316'
];

function App() {
  const [ontology, setOntology] = useState(INITIAL_ONTOLOGY);
  const [text, setText] = useState("");
  const [graphData, setGraphData] = useState({ nodes: [], links: [] });
  const [chatMessages, setChatMessages] = useState([]);
  const [query, setQuery] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  
  // 테마 상태
  const [isDarkMode, setIsDarkMode] = useState(() => {
    const saved = localStorage.getItem('theme');
    return saved ? saved === 'dark' : true;
  });
  
  const [newLabel, setNewLabel] = useState("");
  const [newRel, setNewRel] = useState("");
  
  const fgRef = useRef();

  // 테마 적용 효과
  useEffect(() => {
    if (isDarkMode) {
      document.body.classList.remove('light-mode');
      localStorage.setItem('theme', 'dark');
    } else {
      document.body.classList.add('light-mode');
      localStorage.setItem('theme', 'light');
    }
  }, [isDarkMode]);

  const toggleTheme = () => setIsDarkMode(!isDarkMode);

  const labelColors = useMemo(() => {
    const mapping = {};
    ontology.node_labels.forEach((l, i) => {
      mapping[l.name] = COLORS[i % COLORS.length];
    });
    return mapping;
  }, [ontology.node_labels]);

  const addNodeLabel = () => {
    if (!newLabel || ontology.node_labels.find(l => l.name === newLabel)) return;
    setOntology(prev => ({
      ...prev,
      node_labels: [...prev.node_labels, { name: newLabel, description: "" }]
    }));
    setNewLabel("");
  };

  const removeNodeLabel = (name) => {
    setOntology(prev => ({ ...prev, node_labels: prev.node_labels.filter(l => l.name !== name) }));
  };

  const addRelationshipType = () => {
    if (!newRel || ontology.relationship_types.find(r => r.name === newRel)) return;
    setOntology(prev => ({
      ...prev,
      relationship_types: [...prev.relationship_types, { name: newRel, description: "" }]
    }));
    setNewRel("");
  };

  const removeRelationshipType = (name) => {
    setOntology(prev => ({ ...prev, relationship_types: prev.relationship_types.filter(r => r.name !== name) }));
  };

  const handleExtract = async () => {
    if (!text) return;
    setIsLoading(true);
    try {
      const res = await axios.post(`${API_BASE}/extract`, { text, ontology });
      const newNodes = res.data.nodes.map(n => ({ id: n.id, label: n.label, ...n.properties }));
      const newLinks = res.data.edges.map(e => ({ source: e.source, target: e.target, type: e.type }));
      setGraphData({ nodes: newNodes, links: newLinks });
    } catch (err) {
      console.error(err);
      alert("Extraction failed: " + err.message);
    }
    setIsLoading(false);
  };

  const handleSendQuery = async () => {
    if (!query) return;
    const userMsg = { role: 'user', text: query };
    setChatMessages(prev => [...prev, userMsg]);
    setQuery("");
    
    try {
      const res = await axios.post(`${API_BASE}/chat`, {
        query,
        graph: graphData,
        content: text
      });
      const aiMsg = { role: 'ai', text: res.data.answer };
      setChatMessages(prev => [...prev, aiMsg]);
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="visualizer-container">
      {/* 테마 토글 버튼 */}
      <button className="theme-toggle-btn" onClick={toggleTheme}>
        {isDarkMode ? <Sun size={20} /> : <Moon size={20} />}
      </button>

      {/* Left Panel */}
      <div className="panel left-panel">
        <h2 className="premium-title"><Settings size={20} /> Ontology Editor</h2>
        <div className="editor-container">
          <div className="editor-section">
            <label className="section-label">Node Categories (Labels)</label>
            <div className="token-editor">
              <input value={newLabel} onChange={e => setNewLabel(e.target.value)} placeholder="E.g., Device, Part..." onKeyPress={e => e.key === 'Enter' && addNodeLabel()} />
              <button className="icon-btn" onClick={addNodeLabel}><Plus size={18} /></button>
            </div>
            <div className="token-list">
              {ontology.node_labels.map((l, i) => (
                <span key={i} className="token interactable" style={{ borderColor: labelColors[l.name] }}>
                  <span className="dot" style={{ backgroundColor: labelColors[l.name] }}></span>
                  {l.name}
                  <Trash2 size={12} className="delete-icon" onClick={() => removeNodeLabel(l.name)} />
                </span>
              ))}
            </div>
          </div>
          <div className="editor-section">
            <label className="section-label">Relationship Types</label>
            <div className="token-editor">
              <input value={newRel} onChange={e => setNewRel(e.target.value)} placeholder="E.g., INCLUDES, FIXES..." onKeyPress={e => e.key === 'Enter' && addRelationshipType()} />
              <button className="icon-btn" onClick={addRelationshipType}><Plus size={18} /></button>
            </div>
            <div className="token-list">
              {ontology.relationship_types.map((r, i) => (
                <span key={i} className="token interactable">
                  {r.name}
                  <Trash2 size={12} className="delete-icon" onClick={() => removeRelationshipType(r.name)} />
                </span>
              ))}
            </div>
          </div>
        </div>
        <div className="input-document-section">
          <h2><Database size={20} /> Input Context</h2>
          <textarea placeholder="수리 매뉴얼이나 비정형 텍스트를 입력하세요..." value={text} onChange={(e) => setText(e.target.value)} />
          <button className="primary-btn" onClick={handleExtract} disabled={isLoading}>
            {isLoading ? "Analyzing..." : "Build Knowledge Graph"} <Zap size={16} />
          </button>
        </div>
      </div>

      {/* Main View */}
      <div className="main-view">
        <div className="graph-overlay">
          <h2 className="premium-title"><Network size={22} /> Dynamic Knowledge Graph <span className="badge">AI EXTRACTED</span></h2>
        </div>
        <ForceGraph2D
          ref={fgRef}
          graphData={graphData}
          nodeAutoColorBy="label"
          nodeRelSize={6}
          linkWidth={1.5}
          linkColor={() => isDarkMode ? 'rgba(255, 255, 255, 0.2)' : 'rgba(0, 0, 0, 0.15)'}
          linkDirectionalArrowLength={4}
          linkDirectionalArrowRelPos={1}
          linkCurvature={0.2}
          nodeCanvasObject={(node, ctx, globalScale) => {
            const label = node.id;
            const fontSize = 13/globalScale;
            ctx.font = `${fontSize}px 'Outfit', Sans-Serif`;
            const textWidth = ctx.measureText(label).width;
            const bckgDimensions = [textWidth, fontSize].map(n => n + fontSize * 0.4);

            ctx.beginPath();
            ctx.arc(node.x, node.y, 5, 0, 2 * Math.PI, false);
            ctx.fillStyle = labelColors[node.label] || '#fff';
            ctx.fill();

            ctx.shadowColor = labelColors[node.label] || '#fff';
            ctx.shadowBlur = isDarkMode ? 15 : 5;

            ctx.fillStyle = isDarkMode ? 'rgba(13, 15, 20, 0.85)' : 'rgba(255, 255, 255, 0.9)';
            ctx.roundRect(node.x - bckgDimensions[0] / 2, node.y + 8, bckgDimensions[0], bckgDimensions[1], 4);
            ctx.fill();
            
            ctx.shadowBlur = 0;
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            ctx.fillStyle = isDarkMode ? '#fff' : '#1e293b';
            ctx.fillText(label, node.x, node.y + 8 + bckgDimensions[1]/2);

            ctx.font = `${8/globalScale}px Sans-Serif`;
            ctx.fillStyle = isDarkMode ? 'rgba(255, 255, 255, 0.5)' : 'rgba(30, 41, 59, 0.6)';
            ctx.fillText(node.label.toUpperCase(), node.x, node.y - 12);
            node.__bckgDimensions = bckgDimensions;
          }}
          linkCanvasObjectMode={() => 'after'}
          linkCanvasObject={(link, ctx, globalScale) => {
            const start = link.source, end = link.target;
            if (typeof start !== 'object' || typeof end !== 'object') return;
            const textPos = { x: start.x + (end.x - start.x) * 0.5, y: start.y + (end.y - start.y) * 0.5 };
            const relAngle = Math.atan2(end.y - start.y, end.x - start.x);
            const fontSize = Math.min(8, 8 / globalScale);
            ctx.font = `${fontSize}px Sans-Serif`;
            const textWidth = ctx.measureText(link.type).width;
            ctx.save();
            ctx.translate(textPos.x, textPos.y);
            ctx.rotate(relAngle);
            ctx.fillStyle = isDarkMode ? 'rgba(13, 15, 20, 0.6)' : 'rgba(255, 255, 255, 0.7)';
            ctx.fillRect(-textWidth/2 - 2, -fontSize/2 - 1, textWidth + 4, fontSize + 2);
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            ctx.fillStyle = isDarkMode ? 'rgba(255, 255, 255, 0.6)' : 'rgba(30, 41, 59, 0.7)';
            ctx.fillText(link.type, 0, 0);
            ctx.restore();
          }}
          backgroundColor="transparent"
        />
      </div>

      {/* Right Panel */}
      <div className="panel right-panel">
        <h2 className="premium-title"><MessageSquare size={20} /> Hybrid Intelligence</h2>
        <div className="chat-messages">
          {chatMessages.length === 0 && (
            <div className="empty-chat">
              <Cpu size={48} className="floating-icon" />
              <p>질문을 시작하면 지식 그래프와 문서를<br />입체적으로 분석합니다.</p>
            </div>
          )}
          {chatMessages.map((msg, i) => (
            <div key={i} className={`message ${msg.role}`}>{msg.text}</div>
          ))}
        </div>
        <div className="chat-input-area">
          <input type="text" placeholder="하이브리드 검색 질문..." value={query} onChange={(e) => setQuery(e.target.value)} onKeyPress={(e) => e.key === 'Enter' && handleSendQuery()} />
          <button className="icon-btn search-btn" onClick={handleSendQuery}><Play size={18} /></button>
        </div>
        {graphData.nodes.length > 0 && (
          <div className="stats-box">
            <div className="stats-header"><ShieldCheck size={16} color="var(--secondary-color)" /> Knowledge Integrity</div>
            <div className="stats-content">Nodes: <strong>{graphData.nodes.length}</strong> | Relations: <strong>{graphData.links.length}</strong></div>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
