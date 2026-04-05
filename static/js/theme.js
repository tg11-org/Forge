// TG11 Forge - Theme and Accessibility JavaScript

function initializeTheme() {
    console.log('[Theme.js] Theme initialization started');
    
    // Theme Selector Dropdown Functionality
    const themeSelector = document.getElementById('theme-selector');
    const body = document.body;
    
    console.log('[Theme.js] themeSelector element:', themeSelector);
    console.log('[Theme.js] body element:', body);
    
    if (!themeSelector) {
        console.error('[Theme.js] ERROR: theme-selector element not found!');
        return;
    }
    
    // Load saved theme preference
    const savedTheme = localStorage.getItem('theme') || '';
    console.log('[Theme.js] Loaded saved theme:', savedTheme);
    
    if (savedTheme) {
        body.classList.add(savedTheme);
        themeSelector.value = savedTheme;
        console.log('[Theme.js] Applied saved theme:', savedTheme);
    } else {
        themeSelector.value = '';
    }
    
    // Theme selector change event
    themeSelector.addEventListener('change', function() {
        const selectedTheme = this.value;
        console.log('[Theme.js] Theme changed to:', selectedTheme);
        
        // Remove all theme classes
        body.classList.remove('dark-theme', 'high-contrast-theme', 'sepia-theme', 'cyberpunk-theme');
        
        // Add selected theme class
        if (selectedTheme) {
            body.classList.add(selectedTheme);
            localStorage.setItem('theme', selectedTheme);
            console.log('[Theme.js] Added theme class:', selectedTheme);
        } else {
            localStorage.removeItem('theme');
            console.log('[Theme.js] Removed all theme classes (light mode)');
        }
    });
    
    // Dyslexia Toggle Functionality
    const dyslexiaToggle = document.getElementById('dyslexia-toggle');
    console.log('[Theme.js] dyslexiaToggle element:', dyslexiaToggle);
    
    // Load saved dyslexia preference
    const savedDyslexiaMode = localStorage.getItem('dyslexiaMode');
    if (savedDyslexiaMode === 'true') {
        body.classList.add('dyslexia-mode');
        console.log('[Theme.js] Applied dyslexia mode');
    }
    
    if (dyslexiaToggle) {
        dyslexiaToggle.addEventListener('click', function(e) {
            e.preventDefault();
            body.classList.toggle('dyslexia-mode');
            const isDyslexiaMode = body.classList.contains('dyslexia-mode');
            localStorage.setItem('dyslexiaMode', isDyslexiaMode);
            console.log('[Theme.js] Dyslexia mode toggled:', isDyslexiaMode);
        });
    } else {
        console.warn('[Theme.js] dyslexia-toggle element not found');
    }
    
    console.log('[Theme.js] Initialization complete');
}

// Check if DOM is already loaded
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initializeTheme);
} else {
    // DOM is already loaded
    initializeTheme();
}
