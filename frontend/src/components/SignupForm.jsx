import { use, useState } from 'react';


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
                const data = await response.json();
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
        <form onSubmit={handleSubmit}>
            <label htmlFor="uname"><b>Username</b></label>
            <input 
                type="text" 
                placeholder="Enter Username" 
                name="uname" 
                required
                onChange={(e) => setUsername(e.target.value)}
            />

            <label htmlFor="email"><b>Email</b></label>
            <input 
                type="text" 
                placeholder="Enter Email" 
                name="uname" 
                required
                onChange={(e) => setEmail(e.target.value)}
            />

            <label htmlFor="psw"><b>Password</b></label>
            <input 
                type="password" 
                placeholder="Enter Password" 
                name="psw" 
                required
                onChange={(e) => setPassword(e.target.value)}
            />

            <button type="submit">Signup</button>
            
        </form>
    )
}


export default SignupForm