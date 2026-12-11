import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import LoginForm from "../components/Forms/LoginForm";

const formatError = (detail, fallback) => {
    if (typeof detail === "string") return detail;
    if (detail) return JSON.stringify(detail);
    return fallback;
};

function InvitePage() {
    const { code } = useParams();
    const navigate = useNavigate();
    const [isLoggedIn, setIsLoggedIn] = useState(Boolean(localStorage.getItem("accessToken")));
    const [joining, setJoining] = useState(false);
    const [error, setError] = useState(null);

    useEffect(() => {
        if (!isLoggedIn) return;

        const joinGroup = async () => {
            setJoining(true);
            setError(null);

            try {
                const token = localStorage.getItem("accessToken");
                const response = await fetch(`${import.meta.env.VITE_API_URL}/invite/${code}`, {
                    method: "POST",
                    headers: {
                        "Authorization": `Bearer ${token}`,
                        "Content-Type": "application/json"
                    }
                });

                if (response.ok) {
                    const data = await response.json();
                    navigate(`/groups/${data.group_id}`);
                    return;
                }

                if (response.status === 401) {
                    localStorage.removeItem("accessToken");
                    setIsLoggedIn(false);
                    return;
                }

                const errorData = await response.json().catch(() => null);
                setError(formatError(errorData?.detail, "Could not join this group."));
            } catch (err) {
                console.error("Error joining group", err);
                setError("Network error while joining the group.");
            } finally {
                setJoining(false);
            }
        };

        joinGroup();
    }, [code, isLoggedIn, navigate]);

    if (!isLoggedIn) {
        return (
            <div className="invite-page p-6">
                <p>Log in to join this group.</p>
                <LoginForm redirectTo={null} onSuccess={() => setIsLoggedIn(true)} />
            </div>
        );
    }

    return (
        <div className="invite-page p-6">
            {joining && <p>Joining group...</p>}
            {error && <p className="text-red-500 font-bold">{error}</p>}
        </div>
    );
}

export default InvitePage;
