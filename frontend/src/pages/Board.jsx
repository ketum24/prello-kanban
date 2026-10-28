import TaskCard from "../components/Kanban/TaskCard";


const mockListTitles = ['to-do', 'in-progress', 'done']
const mockTasks = [
    {
        title: 'Research articles',
        status: 'to-do',
    
    },
    {
        title: 'Design homepage',
        status: 'to-do',
    
    },
    {
        title: 'Fix bugs',
        status: 'in-progress',
    
    },
    {
        title: 'Add Chat room',
        status: 'in-progress',
    
    },
    {
        title: 'Test CRUD',
        status: 'done',
    
    },
    {
        title: 'Another task',
        status: 'done',
    
    },
           
]

const columns = mockListTitles.map((status) => {
    const tasksInColumn = mockTasks.filter((task) => task.status === status);
    return {
        status,
        tasks: tasksInColumn,
    }
})

export default function Board() {
    return (
        <div>
            <div className="flex gap-8 divide-x pb-4">
                {columns.map((column) => (
                    <div key={column.status} className="flex flex-1 flex-col gap-4 bg-gray-400 p-4">
                        <div className="flex text-2xl font-bold">
                            <h2 className="capitalize">{column.status}</h2>
                        </div>
                        <div>
                            {column.tasks.map((task) => (
                                
                                <TaskCard task={task}/>


                            ))}
                        </div>
                    </div>


                ))}    
            </div>
        </div>
    )
    
}

// react-intro-kanban app ve data-tasks bakıp basit bir kopyasını yapıcam.

// antigravity ile son chatimde ne yapacağım planlı!