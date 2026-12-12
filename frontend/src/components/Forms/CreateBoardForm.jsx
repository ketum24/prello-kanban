import { useState } from "react"
import { useParams } from "react-router-dom";
import Input from "../ui/Input";
import Button from "../ui/Button";


function CreateBoardForm({ onSuccess }) {
    const [title, setTitle] = useState("");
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
        <form onSubmit={handleSubmit} className="space-y-4">
            <div>
                <label htmlFor="btitle" className="mb-1 block text-sm font-medium text-gray-700">Title</label>
                <Input
                    id="btitle"
                    type="text" 
                    placeholder="Enter Board title"
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                /> 
            </div>

            <Button type="submit" className="w-full">Create</Button>
        </form>
        
    )


}





export default CreateBoardForm
