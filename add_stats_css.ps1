# Quick script to add stats grid CSS to style.css
$filePath = "E:\Data Science\ML_and_DL_project\NLP Project\Agentic AI Research Summary (Flask + Ollama)\static\style.css"
$content = Get-Content $filePath -Raw

# Check if stats-grid already exists
if ($content -notmatch "\.stats-grid") {
    # Find the position after .results-actions
    $insertPosition = $content.IndexOf(".summary-meta {")
    
    $statsCSS = @"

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

"@
    
    $newContent = $content.Insert($insertPosition, $statsCSS)
    $newContent | Set-Content $filePath -NoNewline
    Write-Host "Stats grid CSS added successfully!"
} else {
    Write-Host "Stats grid CSS already exists"
}
