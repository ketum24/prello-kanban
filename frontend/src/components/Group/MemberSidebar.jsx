import { useEffect, useState } from "react";

const roleStyles = {
    admin: "bg-blue-50 text-blue-700",
    member: "bg-gray-100 text-gray-600",
    viewer: "bg-amber-50 text-amber-700",
};

function MemberSidebar({ groupId }) {
    const [members, setMembers] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        const controller = new AbortController();

        const fetchMembers = async () => {
            setLoading(true);
            setError(null);

            try {
                const token = localStorage.getItem("accessToken");
                const response = await fetch(`${import.meta.env.VITE_API_URL}/groups/${groupId}/members`, {
                    method: "GET",
                    headers: {
                        "Authorization": `Bearer ${token}`,
                    },
                    signal: controller.signal,
                });

                if (!response.ok) {
                    setError("Could not load members.");
                    return;
                }

                setMembers(await response.json());
            } catch (err) {
                if (err.name !== "AbortError") {
                    setError("Could not load members.");
                }
            } finally {
                if (!controller.signal.aborted) {
                    setLoading(false);
                }
            }
        };

        fetchMembers();

        return () => controller.abort();
    }, [groupId]);

    return (
        <aside className="hidden w-64 shrink-0 lg:block">
            <div className="sticky top-6 rounded-xl border border-gray-200 bg-white p-4">
                <div className="flex items-center justify-between">
                    <h2 className="text-sm font-semibold text-gray-900">Members</h2>
                    {!loading && !error && (
                        <span className="text-xs text-gray-500">{members.length}</span>
                    )}
                </div>

                {loading && <p className="mt-3 text-xs text-gray-500">Loading...</p>}
                {error && <p className="mt-3 text-xs text-red-600">{error}</p>}
                {!loading && !error && members.length === 0 && (
                    <p className="mt-3 text-xs text-gray-500">No members.</p>
                )}

                <ul className="mt-3 space-y-2">
                    {members.map((member) => (
                        <li key={member.user_id} className="flex items-center justify-between gap-2">
                            <span className="truncate text-sm text-gray-700">{member.username}</span>
                            <span className={`shrink-0 rounded-full px-2 py-0.5 text-[11px] font-medium capitalize ${roleStyles[member.role] ?? roleStyles.member}`}>
                                {member.role}
                            </span>
                        </li>
                    ))}
                </ul>
            </div>
        </aside>
    );
}

export default MemberSidebar;
