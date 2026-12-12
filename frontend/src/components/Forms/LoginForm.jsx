import { useState } from "react";
import { useNavigate } from "react-router-dom";
import Input from "../ui/Input";
import Button from "../ui/Button";
import { validatePassword, validateUsername } from "../../lib/validation";
function LoginForm({ onSuccess, redirectTo = "/dashboard" }) {
    const [username, setUsername] = useState("");
    const [password, setPassword] = useState("");
    const navigate = useNavigate();

    const usernameError = validateUsername(username);
    const passwordError = validatePassword(password);

    const handleSubmit = async (e) => {
        e.preventDefault();
        const userData = {username: username, password: password};
        try {
            const response = await fetch(`${import.meta.env.VITE_API_URL}/auth/login`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded',
                },
                body: new URLSearchParams({
                    username: userData.username,
                    password: userData.password
                })
            });
            if (response.ok) {
                const data = await response.json();
                const token = data.access_token;
                localStorage.setItem('accessToken', token);
                window.dispatchEvent(new Event('auth-changed'));
                
                alert("You are now logged in!")
                setUsername("");
                setPassword("");
                if (onSuccess) onSuccess();
                if (redirectTo) navigate(redirectTo);
            } else {
                alert("Error");
            }
        } catch (error) {
            console.error("Connection error:", error);
            alert("Couldn't connect to the server.")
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
                    aria-invalid={Boolean(usernameError)}
                    aria-describedby="uname-hint"
                />
                <p id="uname-hint" className={`mt-1 text-xs ${username && usernameError ? "text-red-600" : "text-gray-500"}`}>
                    {username && usernameError ? usernameError : "6-30 characters, letters, numbers or underscores."}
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
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    aria-invalid={Boolean(passwordError)}
                    aria-describedby="psw-hint"
                />
                <p id="psw-hint" className={`mt-1 text-xs ${password && passwordError ? "text-red-600" : "text-gray-500"}`}>
                    {password && passwordError ? passwordError : "At least 8 characters."}
                </p>
            </div>

            <Button type="submit" className="w-full">Login</Button>
        </form>
    )
}

export default LoginForm
