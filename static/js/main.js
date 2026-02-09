// CodeSage - Main JavaScript

// Modal functions
function showNewReviewModal() {
    document.getElementById('newReviewModal').style.display = 'block';
}

function closeNewReviewModal() {
    document.getElementById('newReviewModal').style.display = 'none';
    document.getElementById('newReviewForm').reset();
    document.getElementById('reviewStatus').className = 'review-status';
    document.getElementById('reviewStatus').textContent = '';
}

// Close modal when clicking outside
window.onclick = function (event) {
    const modal = document.getElementById('newReviewModal');
    if (event.target === modal) {
        closeNewReviewModal();
    }
}

// Submit new review
async function submitNewReview(event) {
    event.preventDefault();

    const repoName = document.getElementById('repoName').value;
    const prNumber = document.getElementById('prNumber').value;
    const statusDiv = document.getElementById('reviewStatus');

    // Show loading state
    statusDiv.className = 'review-status loading';
    statusDiv.textContent = '🔄 Creating review... This may take a minute.';

    try {
        const response = await fetch('/api/review', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: new URLSearchParams({
                repo_full_name: repoName,
                pr_number: prNumber
            })
        });

        const data = await response.json();

        if (response.ok) {
            statusDiv.className = 'review-status success';
            statusDiv.textContent = `✅ ${data.message}`;

            // Redirect to review page after 2 seconds
            setTimeout(() => {
                window.location.href = data.url;
            }, 2000);
        } else {
            throw new Error(data.detail || 'Failed to create review');
        }
    } catch (error) {
        statusDiv.className = 'review-status error';
        statusDiv.textContent = `❌ Error: ${error.message}`;
    }
}

// Auto-refresh for pending reviews
function checkPendingReviews() {
    const pendingCards = document.querySelectorAll('.review-card.status-pending');

    if (pendingCards.length > 0) {
        // Reload page every 10 seconds if there are pending reviews
        setTimeout(() => {
            location.reload();
        }, 10000);
    }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    checkPendingReviews();

    // Add smooth scroll behavior
    document.documentElement.style.scrollBehavior = 'smooth';

    // Add animation to cards on scroll
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
            }
        });
    }, observerOptions);

    // Observe all cards
    document.querySelectorAll('.review-card, .comment-card').forEach(card => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        card.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
        observer.observe(card);
    });
});

// Copy code snippet to clipboard
function copyCodeSnippet(button) {
    const codeBlock = button.previousElementSibling;
    const code = codeBlock.textContent;

    navigator.clipboard.writeText(code).then(() => {
        button.textContent = '✓ Copied!';
        setTimeout(() => {
            button.textContent = 'Copy';
        }, 2000);
    });
}

// Filter comments by severity
function filterBySeverity(severity) {
    const sections = document.querySelectorAll('.severity-section');

    sections.forEach(section => {
        if (severity === 'all' || section.querySelector(`.severity-heading.severity-${severity}`)) {
            section.style.display = 'block';
        } else {
            section.style.display = 'none';
        }
    });
}

// Filter comments by category
function filterByCategory(category) {
    const comments = document.querySelectorAll('.comment-card');

    comments.forEach(comment => {
        if (category === 'all' || comment.querySelector(`.category-badge.category-${category}`)) {
            comment.style.display = 'block';
        } else {
            comment.style.display = 'none';
        }
    });
}
