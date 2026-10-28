import { useState } from 'react'

const TaskCard = ({
    task
    
}) => {



    return ( //add task assignee if exists, add task id, ..
        <div>
            <div className='border rounded-b-2xl px-3 m-5 bg-gray-200 p-5 font-semibold'>
                <div>
                    {task.title}
                    
                </div>
            </div>
        </div>
    )
}




export default TaskCard