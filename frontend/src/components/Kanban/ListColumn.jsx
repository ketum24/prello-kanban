import { useState } from "react";
import { useSortable } from "@dnd-kit/react/sortable";
import { CollisionPriority } from "@dnd-kit/abstract";

// Sortable Column 

function ListColumn({ id, index, children, title, canDelete = false, onDelete }) {
    const [menuOpen, setMenuOpen] = useState(false);
    const { ref: sortableRef, handleRef, isDragging } = useSortable({
        id,
        index,
        type: 'column',
        accept: ['item', 'column'],
        collisionPriority: CollisionPriority.Low,
    });

    return (
        <div ref={sortableRef} className={`flex w-72 shrink-0 flex-col rounded-xl border border-gray-200 bg-gray-50 p-3 ${isDragging ? 'opacity-50' : ''}`}>
            <div className="flex items-start justify-between gap-2 pb-3">
                <div ref={handleRef} className="cursor-grab select-none font-semibold capitalize text-gray-700 active:cursor-grabbing">
                    <h3>{title}</h3>
                </div>
                {canDelete && (
                    <div className="relative">
                        <button
                            type="button"
                            className="rounded-lg px-1.5 text-gray-400 transition-colors hover:bg-gray-200 hover:text-gray-600"
                            aria-label="List actions"
                            aria-haspopup="menu"
                            aria-expanded={menuOpen}
                            onClick={() => setMenuOpen((open) => !open)}
                        >
                            ⋯
                        </button>
                        {menuOpen && (
                            <div className="absolute right-0 z-10 mt-1 w-36 rounded-lg border border-gray-200 bg-white py-1 shadow-lg" role="menu">
                                <button
                                    type="button"
                                    role="menuitem"
                                    className="block w-full px-3 py-2 text-left text-sm text-red-600 transition-colors hover:bg-red-50"
                                    onClick={() => {
                                        setMenuOpen(false);
                                        if (onDelete) onDelete();
                                    }}
                                >
                                    Delete list
                                </button>
                            </div>
                        )}
                    </div>
                )}
            </div>
            <div className="task-list min-h-24 flex flex-col gap-2">
                {children}
            </div>
        </div>
    );
}



export default ListColumn
