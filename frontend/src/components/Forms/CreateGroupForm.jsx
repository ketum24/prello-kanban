import { useState } from "react"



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
        <form onSubmit={handleSubmit} className="create-group-form">
            <label htmlFor="gname"><b>Name</b></label>
            <input
                type="text" 
                placeholder="Enter group name"
                value={name}
                onChange={(e) => setName(e.target.value)}
            />
            <label htmlFor="description"><b>Description</b></label>
            <input
                type="text" 
                placeholder="Enter description"
                value={description}
                onChange={(e) => setDescription(e.target.value)}
            />            
            <button type="submit">Create</button>
        </form>
        
    )


}






export default CreateGroupForm