import { useSortable } from "@dnd-kit/react/sortable";
import { CollisionPriority } from "@dnd-kit/abstract";

// Sortable Column 

function ListColumn({ id, index, children, title }) {
    const { ref: sortableRef, handleRef, isDragging } = useSortable({
        id,
        index,
        type: 'column',
        accept: ['item', 'column'],
        collisionPriority: CollisionPriority.Low,
    });

    return (
        <div ref={sortableRef} className={`w-72 shrink-0 bg-gray-100 rounded-lg p-3 flex flex-col ${isDragging ? 'opacity-50' : ''}`}>
            <div ref={handleRef} className="cursor-grab active:cursor-grabbing select-none pb-2 font-semibold text-gray-700 capitalize">
                <h3>{title}</h3>
            </div>
            <div className="task-list min-h-24 flex flex-col gap-2">
                {children}
            </div>
        </div>
    );
}



export default ListColumn
