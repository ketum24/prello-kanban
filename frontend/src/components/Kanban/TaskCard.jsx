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
        <div ref={ref} className={`task-card p-3 bg-white rounded-md shadow-xs border border-gray-200 cursor-grab active:cursor-grabbing active:border-2 active:border-blue-600 hover:opacity-90 hover:border-green-600 select-none text-sm text-gray-800 ${isDragging ? 'opacity-50' : ''}`}>
            <div>{title}</div>





        </div>
    );
}


export default TaskCard