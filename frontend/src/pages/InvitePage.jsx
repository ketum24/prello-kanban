import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import LoginForm from "../components/Forms/LoginForm";
import PageLayout from "../components/ui/PageLayout";
import Card from "../components/ui/Card";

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
            <PageLayout>
                <div className="mx-auto max-w-md">
                    <Card className="p-6">
                        <h1 className="text-lg font-semibold text-gray-900">Join this group</h1>
                        <p className="mt-1 text-sm text-gray-500">Log in to accept the invite.</p>
                        <div className="mt-5">
                            <LoginForm redirectTo={null} onSuccess={() => setIsLoggedIn(true)} />
                        </div>
                    </Card>
                </div>
            </PageLayout>
        );
    }

    return (
        <PageLayout>
            <div className="mx-auto max-w-md">
                <Card className="p-6">
                    {joining && <p className="text-sm text-gray-600">Joining group...</p>}
                    {error && (
                        <div>
                            <p className="text-sm font-medium text-red-600">{error}</p>
                            <Link to="/dashboard" className="mt-4 inline-block text-sm font-medium text-blue-600 hover:text-blue-700">
                                Go to dashboard
                            </Link>
                        </div>
                    )}
                </Card>
            </div>
        </PageLayout>
    );
}

export default InvitePage;
