"""
Add stats-grid CSS to style.css
"""
import os

css_file = r"E:\Data Science\ML_and_DL_project\NLP Project\Agentic AI Research Summary (Flask + Ollama)\static\style.css"

# Read current content
with open(css_file, 'r', encoding='utf-8') as f:
    content = f.read()

# Check if stats-grid already exists
if '.stats-grid' in content:
    print("[OK] Stats-grid CSS already exists!")
else:
    # CSS to insert
    stats_css = """
/* ============================================
   Stats Grid
   ============================================ */
.stats-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: var(--spacing-md);
    margin-bottom: var(--spacing-lg);
}

.stat-card {
    background: var(--bg-secondary);
    border: 2px solid var(--border);
    border-radius: var(--radius-md);
    padding: var(--spacing-md);
    display: flex;
    align-items: center;
    gap: var(--spacing-md);
    transition: var(--transition);
}

.stat-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 5px 15px var(--shadow);
    border-color: var(--primary);
}

.stat-card i {
    font-size: 2rem;
    color: var(--primary);
}

.stat-card.success i {
    color: var(--success);
}

.stat-card.warning i {
    color: var(--warning);
}

.stat-info {
    display: flex;
    flex-direction: column;
}

.stat-value {
    font-size: 1.5rem;
    font-weight: 700;
    color: var(--text-primary);
    line-height: 1;
    margin-bottom: 0.25rem;
}

.stat-label {
    font-size: 0.85rem;
    color: var(--text-secondary);
}

"""
    
    # Find position to insert (after .results-actions)
    insert_pos = content.find('.summary-meta {')
    
    if insert_pos != -1:
        new_content = content[:insert_pos] + stats_css + content[insert_pos:]
        
        # Write back
        with open(css_file, 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        print("[SUCCESS] Stats-grid CSS added!")
        print(f"           Inserted at position {insert_pos}")
    else:
        print("[ERROR] Could not find insertion point!")
