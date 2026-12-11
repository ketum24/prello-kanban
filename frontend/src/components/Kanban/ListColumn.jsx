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
        <div ref={sortableRef} className={`flex w-72 shrink-0 flex-col rounded-xl border border-gray-200 bg-gray-50 p-3 ${isDragging ? 'opacity-50' : ''}`}>
            <div ref={handleRef} className="cursor-grab select-none pb-3 font-semibold capitalize text-gray-700 active:cursor-grabbing">
                <h3>{title}</h3>
            </div>
            <div className="task-list min-h-24 flex flex-col gap-2">
                {children}
            </div>
        </div>
    );
}



export default ListColumn
