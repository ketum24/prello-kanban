import { useState } from 'react';
import Input from '../ui/Input';
import Button from '../ui/Button';


function SignupForm() {
    const [username, setUsername] = useState("");
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");

    const handleSubmit = async (e) => {
        e.preventDefault();
        const userData = {username: username, email: email, password: password}
        try {
            const response = await fetch(`${import.meta.env.VITE_API_URL}/users/register`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(userData)
            });
            if (response.ok) {
                await response.json();
                alert("Account created successfully");
                setUsername("");
                setEmail("");
                setPassword("");
            } else {
                alert("Error")
            }

        } catch (error) {
            console.error("Connection error:", error),
            alert("Error")
        }




    };


    return (
        <form onSubmit={handleSubmit} className="space-y-4">
            <div>
                <label htmlFor="uname" className="mb-1 block text-sm font-medium text-gray-700">Username</label>
                <Input 
                    id="uname"
                    type="text" 
                    placeholder="Enter Username" 
                    name="uname" 
                    required
                    value={username}
                    onChange={(e) => setUsername(e.target.value)}
                />
            </div>

            <div>
                <label htmlFor="email" className="mb-1 block text-sm font-medium text-gray-700">Email</label>
                <Input 
                    id="email"
                    type="text" 
                    placeholder="Enter Email" 
                    name="email" 
                    required
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                />
            </div>

            <div>
                <label htmlFor="psw" className="mb-1 block text-sm font-medium text-gray-700">Password</label>
                <Input
                    id="psw"
                    type="password"
                    placeholder="Enter Password"
                    name="psw"
                    required
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                />
            </div>

            <Button type="submit" className="w-full">Signup</Button>
        </form>
    )
}


export default SignupForm
