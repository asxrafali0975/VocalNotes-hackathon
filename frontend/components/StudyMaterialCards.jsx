import Icon from './Icon.jsx'

export default function StudyMaterialCards({ topic, generating }) {
  return (
    <div className="detail-grid">
      <section className="detail-card summary-card">
        <div className="card-heading">
          <div className="card-title">
            <span className="card-icon summary-icon"><Icon name="sparkle" size={17} /></span>
            <div><h3>Summary</h3><span>Key ideas from your voice</span></div>
          </div>
          <span className="ai-chip">5 KEY IDEAS</span>
        </div>
        {topic.summary ? (
          <>
            {topic.shortSummary && <p className="generated-overview">{topic.shortSummary}</p>}
            <ol className="summary-list">
              {topic.summary.map((point, index) => (
                <li key={`${index}-${point}`}>
                  <span>{String(index + 1).padStart(2, '0')}</span>
                  <p>{point}</p>
                </li>
              ))}
            </ol>
          </>
        ) : (
          <div className="empty-detail">
            <Icon name="sparkle" size={20} />
            <p>
              {generating
                ? 'Creating a summary from your recording…'
                : 'Your summary will appear here after you record your voice.'}
            </p>
          </div>
        )}
      </section>

      <section className="detail-card diagram-card">
        <div className="card-heading">
          <div className="card-title">
            <span className="card-icon diagram-icon"><Icon name="diagram" size={17} /></span>
            <div><h3>Diagram</h3><span>A visual of the ideas you spoke about</span></div>
          </div>
        </div>
        {topic.diagram ? (
          <div className="flowchart">
            {topic.diagram.map((step, index) => (
              <div className="flow-step-wrap" key={step}>
                <div className={`flow-step step-${index % 4}`}>
                  <span className="flow-step-number">0{index + 1}</span>
                  <span>{step}</span>
                </div>
                {index < topic.diagram.length - 1 && (
                  <div className="flow-connector"><span /></div>
                )}
              </div>
            ))}
          </div>
        ) : (
          <div className="empty-detail diagram-empty">
            <Icon name="diagram" size={20} />
            <p>
              {generating
                ? 'Creating a diagram from your recording…'
                : 'Your diagram will appear here after you record your voice.'}
            </p>
          </div>
        )}
        {topic.diagram && (
          <div className="diagram-caption"><span /> Follow the concept step by step</div>
        )}
      </section>
    </div>
  )
}
