import { useState } from "react"
import { useParams } from "react-router-dom";


function CreateBoardForm({ onSuccess }) {
    const [title, setTitle] = useState("");
    const [description, setDescription] = useState("");
    const { group_id } = useParams();
    
    const handleSubmit = async (e) => {
        e.preventDefault();
        const newBoard = {'title': title, 'group_id': group_id};
        try {
            const token = localStorage.getItem('accessToken')
            const response = await fetch(`${import.meta.env.VITE_API_URL}/groups/${group_id}/boards`,
                {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'  
                    },
                    body: JSON.stringify(newBoard)
                }
            );
            if (response.ok) {
                const data = await response.json()
                setTitle("");
                setDescription("");
                alert("New Board created successfully.");
                if (onSuccess) onSuccess(data);
            } else {
                alert("Error creating Board")
            }
        } catch (error) {
            console.error("Error:", error)
        }
    }


    return (
        <form onSubmit={handleSubmit} classtitle="create-Board-form">
            <label htmlFor="btitle"><b>title</b></label>
            <input
                type="text" 
                placeholder="Enter Board title"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
            />     
            <button type="submit">Create</button>
        </form>
        
    )


}






export default CreateBoardForm