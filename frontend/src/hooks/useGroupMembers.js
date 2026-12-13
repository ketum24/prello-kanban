import { useEffect, useState } from "react";

// Shared roster fetch for the board sidebar and the assignee dropdown.
export function useGroupMembers(groupId) {
    const [data, setData] = useState({ groupId: null, members: [], error: null });

    useEffect(() => {
        if (!groupId) return;

        const controller = new AbortController();

        const fetchMembers = async () => {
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
                    setData({ groupId, members: [], error: "Could not load members." });
                    return;
                }

                setData({ groupId, members: await response.json(), error: null });
            } catch (err) {
                if (err.name !== "AbortError") {
                    setData({ groupId, members: [], error: "Could not load members." });
                }
            }
        };

        fetchMembers();

        return () => controller.abort();
    }, [groupId]);

    // Loading is derived so the effect never has to set state synchronously.
    const loading = Boolean(groupId) && data.groupId !== groupId;

    return {
        members: data.groupId === groupId ? data.members : [],
        loading,
        error: data.groupId === groupId ? data.error : null,
    };
}

export default useGroupMembers;
