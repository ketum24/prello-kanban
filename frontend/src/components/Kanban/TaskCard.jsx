import {useSortable} from "@dnd-kit/react/sortable";

// Sortable Item
function TaskCard({ id, title, index, group}) {
    const { ref, isDragging } = useSortable({
        id,
        index,
        group,
        type: 'item',
        accept: 'item'
    });

    return ( //add task assignee if exists, add task id, ..
        <div ref={ref} className={`task-card cursor-grab select-none rounded-lg border border-gray-200 bg-white p-3 text-sm text-gray-800 shadow-sm transition-colors hover:border-blue-300 active:cursor-grabbing ${isDragging ? 'opacity-50' : ''}`}>
            <div>{title}</div>





        </div>
    );
}


export default TaskCard