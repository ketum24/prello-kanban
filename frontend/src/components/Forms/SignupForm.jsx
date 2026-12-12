import { useState } from 'react';
import Input from '../ui/Input';
import Button from '../ui/Button';
import { validateEmail, validatePassword, validateUsername } from '../../lib/validation';


function SignupForm() {
    const [username, setUsername] = useState("");
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");

    const usernameError = validateUsername(username);
    const emailError = validateEmail(email);
    const passwordError = validatePassword(password);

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
                    minLength={6}
                    maxLength={30}
                    value={username}
                    onChange={(e) => setUsername(e.target.value)}
                    aria-invalid={Boolean(usernameError)}
                    aria-describedby="uname-hint"
                />
                <p id="uname-hint" className={`mt-1 text-xs ${username && usernameError ? "text-red-600" : "text-gray-500"}`}>
                    {username && usernameError ? usernameError : "6-30 characters, letters, numbers or underscores."}
                </p>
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
                    aria-invalid={Boolean(emailError)}
                    aria-describedby="email-hint"
                />
                <p id="email-hint" className={`mt-1 text-xs ${email && emailError ? "text-red-600" : "text-gray-500"}`}>
                    {email && emailError ? emailError : "We'll use this to identify your account."}
                </p>
            </div>

            <div>
                <label htmlFor="psw" className="mb-1 block text-sm font-medium text-gray-700">Password</label>
                <Input
                    id="psw"
                    type="password"
                    placeholder="Enter Password"
                    name="psw"
                    required
                    minLength={8}
                    maxLength={100}
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    aria-invalid={Boolean(passwordError)}
                    aria-describedby="psw-hint"
                />
                <p id="psw-hint" className={`mt-1 text-xs ${password && passwordError ? "text-red-600" : "text-gray-500"}`}>
                    {password && passwordError ? passwordError : "8-100 characters."}
                </p>
            </div>

            <Button type="submit" className="w-full">Signup</Button>
        </form>
    )
}


export default SignupForm
