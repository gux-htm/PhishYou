/**
 * PhishYou Timing Tracker
 * Tracks user interaction timing and behavioral patterns
 */

class TimingTracker {
    constructor(sessionId, messageId) {
        this.sessionId = sessionId;
        this.messageId = messageId;
        this.events = [];
        this.pageLoadTime = Date.now();
        this.mouseMovements = [];
        this.formInteractions = [];
        this.visibleTime = 0;
        this.lastVisibilityChange = Date.now();
        this.sendInterval = null;
        
        this.initializeTracking();
        this.startPeriodicSend();
    }
    
    initializeTracking() {
        // Page visibility
        document.addEventListener('visibilitychange', () => {
            this.trackVisibilityChange();
        });
        
        // Mouse movements (sampled every 100ms)
        let lastMouseTrack = 0;
        document.addEventListener('mousemove', (e) => {
            const now = Date.now();
            if (now - lastMouseTrack > 100) {
                this.mouseMovements.push({
                    x: e.clientX,
                    y: e.clientY,
                    timestamp: now
                });
                lastMouseTrack = now;
                
                // Keep only last 1000 movements to prevent memory issues
                if (this.mouseMovements.length > 1000) {
                    this.mouseMovements = this.mouseMovements.slice(-1000);
                }
            }
        });
        
        // Track clicks
        document.addEventListener('click', (e) => {
            this.trackEvent('click', {
                x: e.clientX,
                y: e.clientY,
                target: e.target.tagName,
                targetId: e.target.id,
                targetClass: e.target.className
            });
        });
        
        // Form field interactions
        this.trackFormFields();
        
        // Track link clicks
        this.trackLinks();
        
        // Page unload
        window.addEventListener('beforeunload', () => {
            this.sendTimingData();
        });
        
        // Track form submissions
        const forms = document.querySelectorAll('form');
        forms.forEach(form => {
            form.addEventListener('submit', (e) => {
                this.trackEvent('form_submit', {
                    formId: form.id,
                    formAction: form.action
                });
                this.sendTimingData();
            });
        });
    }
    
    trackVisibilityChange() {
        if (document.hidden) {
            this.visibleTime += Date.now() - this.lastVisibilityChange;
            this.trackEvent('visibility_change', {
                visible: false,
                visibleTime: this.visibleTime
            });
        } else {
            this.lastVisibilityChange = Date.now();
            this.trackEvent('visibility_change', {
                visible: true
            });
        }
    }
    
    trackFormFields() {
        const fields = document.querySelectorAll('input, textarea, select');
        
        fields.forEach(field => {
            // Focus event
            field.addEventListener('focus', (e) => {
                this.formInteractions.push({
                    type: 'field_focus',
                    fieldName: e.target.name,
                    fieldType: e.target.type,
                    fieldId: e.target.id,
                    timestamp: Date.now(),
                    timeFromLoad: Date.now() - this.pageLoadTime
                });
            });
            
            // Blur event
            field.addEventListener('blur', (e) => {
                this.formInteractions.push({
                    type: 'field_blur',
                    fieldName: e.target.name,
                    fieldType: e.target.type,
                    fieldId: e.target.id,
                    timestamp: Date.now(),
                    timeFromLoad: Date.now() - this.pageLoadTime
                });
            });
            
            // Input event (typing)
            let inputTimer;
            field.addEventListener('input', (e) => {
                clearTimeout(inputTimer);
                inputTimer = setTimeout(() => {
                    this.formInteractions.push({
                        type: 'field_input',
                        fieldName: e.target.name,
                        fieldType: e.target.type,
                        valueLength: e.target.value.length,
                        timestamp: Date.now(),
                        timeFromLoad: Date.now() - this.pageLoadTime
                    });
                }, 300); // Debounce
            });
            
            // Paste event
            field.addEventListener('paste', (e) => {
                this.formInteractions.push({
                    type: 'field_paste',
                    fieldName: e.target.name,
                    fieldType: e.target.type,
                    timestamp: Date.now(),
                    timeFromLoad: Date.now() - this.pageLoadTime
                });
            });
            
            // Change event
            field.addEventListener('change', (e) => {
                this.formInteractions.push({
                    type: 'field_change',
                    fieldName: e.target.name,
                    fieldType: e.target.type,
                    timestamp: Date.now(),
                    timeFromLoad: Date.now() - this.pageLoadTime
                });
            });
        });
    }
    
    trackLinks() {
        const links = document.querySelectorAll('a');
        
        links.forEach(link => {
            link.addEventListener('click', (e) => {
                this.trackEvent('link_click', {
                    href: link.href,
                    text: link.textContent.substring(0, 100),
                    target: link.target
                });
            });
        });
    }
    
    trackEvent(eventType, data = {}) {
        this.events.push({
            type: eventType,
            timestamp: Date.now(),
            timeFromLoad: Date.now() - this.pageLoadTime,
            data: data
        });
        
        // Keep only last 500 events
        if (this.events.length > 500) {
            this.events = this.events.slice(-500);
        }
    }
    
    calculateMouseMetrics() {
        if (this.mouseMovements.length < 2) {
            return null;
        }
        
        let totalDistance = 0;
        const velocities = [];
        
        for (let i = 1; i < this.mouseMovements.length; i++) {
            const prev = this.mouseMovements[i - 1];
            const curr = this.mouseMovements[i];
            
            const distance = Math.sqrt(
                Math.pow(curr.x - prev.x, 2) + 
                Math.pow(curr.y - prev.y, 2)
            );
            
            const timeDelta = (curr.timestamp - prev.timestamp) / 1000;
            const velocity = timeDelta > 0 ? distance / timeDelta : 0;
            
            totalDistance += distance;
            velocities.push(velocity);
        }
        
        const avgVelocity = velocities.reduce((a, b) => a + b, 0) / velocities.length;
        const mean = avgVelocity;
        const variance = velocities.reduce((sum, v) => sum + Math.pow(v - mean, 2), 0) / velocities.length;
        
        return {
            totalDistance: Math.round(totalDistance),
            avgVelocity: Math.round(avgVelocity * 100) / 100,
            velocityVariance: Math.round(variance * 100) / 100,
            movementCount: this.mouseMovements.length
        };
    }
    
    getVisibleTime() {
        if (!document.hidden) {
            return this.visibleTime + (Date.now() - this.lastVisibilityChange);
        }
        return this.visibleTime;
    }
    
    calculateFormMetrics() {
        const focusEvents = this.formInteractions.filter(i => i.type === 'field_focus');
        const pasteEvents = this.formInteractions.filter(i => i.type === 'field_paste');
        const inputEvents = this.formInteractions.filter(i => i.type === 'field_input');
        
        // Calculate time to first interaction
        const firstInteraction = focusEvents.length > 0 ? focusEvents[0].timeFromLoad : null;
        
        return {
            fieldCount: new Set(focusEvents.map(f => f.fieldName)).size,
            pasteCount: pasteEvents.length,
            editCount: inputEvents.length,
            timeToFirstInteraction: firstInteraction
        };
    }
    
    sendTimingData() {
        const payload = {
            sessionId: this.sessionId,
            messageId: this.messageId,
            pageLoadTime: this.pageLoadTime,
            events: this.events,
            formInteractions: this.formInteractions,
            mouseMetrics: this.calculateMouseMetrics(),
            formMetrics: this.calculateFormMetrics(),
            pageVisibleTime: Math.round(this.getVisibleTime()),
            pageDwellTime: Date.now() - this.pageLoadTime,
            userAgent: navigator.userAgent,
            screenResolution: `${screen.width}x${screen.height}`,
            viewport: `${window.innerWidth}x${window.innerHeight}`,
            language: navigator.language,
            platform: navigator.platform
        };
        
        // Send via beacon API (works even during page unload)
        const blob = new Blob([JSON.stringify(payload)], { type: 'application/json' });
        navigator.sendBeacon('/api/v1/tracking/timing', blob);
        
        // Clear sent data to save memory
        this.events = [];
        this.formInteractions = [];
        // Keep mouse movements for continuous tracking
    }
    
    startPeriodicSend() {
        // Send timing data every 30 seconds
        this.sendInterval = setInterval(() => {
            this.sendTimingData();
        }, 30000);
    }
    
    stop() {
        if (this.sendInterval) {
            clearInterval(this.sendInterval);
        }
        this.sendTimingData();
    }
}

// Auto-initialize if session and message IDs are in URL
(function() {
    const urlParams = new URLSearchParams(window.location.search);
    const sessionId = urlParams.get('sid');
    const messageId = urlParams.get('mid');
    
    if (sessionId && messageId) {
        window.timingTracker = new TimingTracker(sessionId, messageId);
    }
})();

// Export for use in other scripts
if (typeof module !== 'undefined' && module.exports) {
    module.exports = TimingTracker;
}
