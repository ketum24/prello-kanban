import { useState } from "react"
import Input from "../ui/Input"
import Button from "../ui/Button"



function CreateGroupForm({ onSuccess }) {
    const [name, setName] = useState("");
    const [description, setDescription] = useState("");
    
    const handleSubmit = async (e) => {
        e.preventDefault();
        const newGroup = {'name': name, 'description': description};
        try {
            const token = localStorage.getItem('accessToken')
            const response = await fetch(`${import.meta.env.VITE_API_URL}/groups`,
                {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'  
                    },
                    body: JSON.stringify(newGroup)
                }
            );
            if (response.ok) {
                const data = await response.json()
                setName("");
                setDescription("");
                alert("New group created successfully.");
                if (onSuccess) onSuccess(data);
            } else {
                const errorData = await response.json().catch(() => null);
                alert(errorData?.detail || "Error creating group");
            }

        } catch (error) {
            console.error("Error:", error)
        }
    }


    return (
        <form onSubmit={handleSubmit} className="space-y-4">
            <div>
                <label htmlFor="gname" className="mb-1 block text-sm font-medium text-gray-700">Name</label>
                <Input
                    id="gname"
                    type="text" 
                    placeholder="Enter group name"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                />
            </div>

            <div>
                <label htmlFor="description" className="mb-1 block text-sm font-medium text-gray-700">Description</label>
                <Input
                    id="description"
                    type="text" 
                    placeholder="Enter description"
                    value={description}
                    onChange={(e) => setDescription(e.target.value)}
                /> 
            </div>

            <Button type="submit" className="w-full">Create</Button>
        </form>
        
    )


}





export default CreateGroupForm
