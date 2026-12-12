import { useState } from "react"
import { useParams } from "react-router-dom";
import Input from "../ui/Input";
import Button from "../ui/Button";


function CreateListForm({ onSuccess }) {
    const [title, setTitle] = useState("");
    const { board_id } = useParams();
    
    const handleSubmit = async (e) => {
        e.preventDefault();
        const newList = {'title': title, 'board_id': board_id};
        try {
            const token = localStorage.getItem('accessToken')
            const response = await fetch(`${import.meta.env.VITE_API_URL}/boards/${board_id}/lists`,
                {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'  
                    },
                    body: JSON.stringify(newList)
                }
            );
            if (response.ok) {
                const data = await response.json()
                setTitle("");
                // setDescription("");
                // alert("New List created successfully.");
                if (onSuccess) onSuccess(data);
                return data;
            } else {
                const errorData = await response.json().catch(() => null);
                const detail = errorData?.detail;
                alert(typeof detail === "string" ? detail : (detail ? JSON.stringify(detail) : "Error creating list"));
            }
        } catch (error) {
            console.error("Error:", error)
        }
    }


    return (
        <form onSubmit={handleSubmit} className="space-y-4">
            <div>
                <label htmlFor="list-title" className="mb-1 block text-sm font-medium text-gray-700">Title</label>
                <Input 
                    id="list-title"
                    type="text" 
                    placeholder="Enter List title"
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                    maxLength={30}
                    pattern="[A-Za-z0-9, ]+"
                    title="Up to 30 characters: letters, numbers, spaces and commas only"
                    required
                /> 
            </div>

            <Button type="submit" className="w-full">Create</Button>
        </form>
        
    )


}





export default CreateListForm
