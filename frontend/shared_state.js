/**
 * Shared state management between pages
 * Allows communication between index.html and kanban.html
 */

// Event names
const EVENTS = {
    TASK_CREATED: 'task_created',
    TASK_UPDATED: 'task_updated',
    TASK_DELETED: 'task_deleted',
    REFRESH_KANBAN: 'refresh_kanban'
};

// Storage key for events
const EVENT_STORAGE_KEY = 'task_manager_events';

/**
 * Emit event to other pages
 */
function emitEvent(eventName, data = {}) {
    try {
        // Store in localStorage for cross-tab communication
        const events = JSON.parse(localStorage.getItem(EVENT_STORAGE_KEY) || '[]');
        events.push({
            name: eventName,
            data: data,
            timestamp: Date.now()
        });
        // Keep only last 10 events
        if (events.length > 10) {
            events.shift();
        }
        localStorage.setItem(EVENT_STORAGE_KEY, JSON.stringify(events));
        
        // Also trigger storage event for same-tab communication
        window.dispatchEvent(new StorageEvent('storage', {
            key: EVENT_STORAGE_KEY,
            newValue: JSON.stringify(events)
        }));
        
        // Dispatch custom event for same window
        window.dispatchEvent(new CustomEvent(eventName, { detail: data }));
    } catch (error) {
        console.error('Error emitting event:', error);
    }
}

/**
 * Listen for events
 */
function onEvent(eventName, callback) {
    // Listen for custom events in same window
    window.addEventListener(eventName, (e) => {
        callback(e.detail || {});
    });
    
    // Listen for storage events (cross-tab)
    window.addEventListener('storage', (e) => {
        if (e.key === EVENT_STORAGE_KEY && e.newValue) {
            try {
                const events = JSON.parse(e.newValue);
                const recentEvent = events[events.length - 1];
                if (recentEvent && recentEvent.name === eventName) {
                    callback(recentEvent.data || {});
                }
            } catch (error) {
                console.error('Error parsing storage event:', error);
            }
        }
    });
    
    // Poll for new events (для надійної синхронізації)
    let lastEventTimestamp = Date.now() - 5000; // Починаємо з 5 секунд назад, щоб побачити недавні події
    const pollInterval = setInterval(() => {
        try {
            const events = JSON.parse(localStorage.getItem(EVENT_STORAGE_KEY) || '[]');
            const newEvents = events.filter(e => 
                e.name === eventName && e.timestamp > lastEventTimestamp
            );
            
            if (newEvents.length > 0) {
                const latestEvent = newEvents[newEvents.length - 1];
                lastEventTimestamp = latestEvent.timestamp;
                callback(latestEvent.data || {});
            }
        } catch (error) {
            console.error('Error polling events:', error);
            clearInterval(pollInterval);
        }
    }, 1000); // Перевіряти кожну секунду
    
    // Зберігаємо інтервал для можливості очищення
    if (!window._sharedStateIntervals) {
        window._sharedStateIntervals = [];
    }
    window._sharedStateIntervals.push(pollInterval);
    
    // Check for existing events on load
    try {
        const events = JSON.parse(localStorage.getItem(EVENT_STORAGE_KEY) || '[]');
        const recentEvent = events.find(e => e.name === eventName);
        if (recentEvent && Date.now() - recentEvent.timestamp < 2000) {
            // Event was just created (within 2 seconds)
            lastEventTimestamp = recentEvent.timestamp;
            callback(recentEvent.data || {});
        } else if (events.length > 0) {
            // Встановити останній timestamp
            const lastEvent = events[events.length - 1];
            lastEventTimestamp = lastEvent.timestamp;
        }
    } catch (error) {
        console.error('Error checking existing events:', error);
    }
}

// Export for use in other scripts
window.SharedState = {
    emitEvent,
    onEvent,
    EVENTS
};

