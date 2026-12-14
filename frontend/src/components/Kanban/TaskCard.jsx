import { useRef } from "react";
import {useSortable} from "@dnd-kit/react/sortable";
import { dueDateToInput } from "../../lib/taskDates";

// Sortable Item
function TaskCard({ id, title, index, group, dueDate, completed, onClick }) {
    const { ref, isDragging } = useSortable({
        id,
        index,
        group,
        type: 'item',
        accept: 'item'
    });

    // A click still fires after a drag on some browsers. Remember where the
    // pointer went down and only open the edit modal for near-stationary clicks.
    const pointerStartRef = useRef(null);

    const handlePointerDown = (event) => {
        pointerStartRef.current = { x: event.clientX, y: event.clientY };
    };

    const handleClick = (event) => {
        const start = pointerStartRef.current;
        pointerStartRef.current = null;
        if (!start || !onClick) return;

        const distance = Math.hypot(event.clientX - start.x, event.clientY - start.y);
        if (distance > 4) return;

        onClick();
    };

    return (
        <div
            ref={ref}
            onPointerDown={handlePointerDown}
            onClick={handleClick}
            className={`task-card cursor-grab select-none rounded-lg border border-gray-200 bg-white p-3 text-sm text-gray-800 shadow-sm transition-colors hover:border-blue-300 active:cursor-grabbing ${isDragging ? 'opacity-50' : ''}`}
        >
            <div className="flex items-start justify-between gap-2">
                <span className={completed ? "text-gray-400 line-through" : ""}>{title}</span>
                {completed && (
                    <span className="shrink-0 text-green-600" aria-label="Completed">✓</span>
                )}
            </div>
            <p className="mt-2 text-xs text-gray-500">
                Due {dueDateToInput(dueDate) || "—"}
            </p>
        </div>
    );
}


export default TaskCard
