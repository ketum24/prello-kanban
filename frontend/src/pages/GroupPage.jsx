import { useEffect, useState, } from "react";
import { useParams } from 'react-router-dom';
import CreateBoardForm from "../components/Forms/CreateBoardForm";
import GroupBoardTable from "../components/Group/GroupBoardTable";
import GrpInvtLinkGenerator from "../components/Group/GrpInvtLinkGenerator";

function GroupDetail() {
    const { group_id } = useParams();
    const [isAdmin, setIsAdmin] = useState(false);
    const [showCreateBoardForm, setShowCreateBoardForm] = useState(false);
    const [refreshKey, setRefreshKey] = useState(0);
    const [error, setError] = useState(null);

    const handleBoardCreated = () => {
        setShowCreateBoardForm(false);
        setRefreshKey((prev) => prev + 1);
    }

    useEffect(() => {
        const fetchRole = async () => {
            /* FETCH MEMBER GROUP ROLE */ 
            try {
                const token = localStorage.getItem('accessToken');
                const response = await fetch(`${import.meta.env.VITE_API_URL}/groups/${group_id}/members/me`, {
                    method: 'GET',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                });
                if (response.ok) {
                    const data = await response.json();
                    if (data.role === "admin") {
                        setIsAdmin(true)
                        setShowCreateBoardForm(true)
                    }
                    
                } else {
                    setError("Failed to fetch group role.");
                }
            } catch (err) {
                console.error("Error fetching role:", err);
                setError("Network error fetching role.");
            }
        };

        fetchRole();
    }, [group_id]);

    return (
        /* TODO <button className="invite-user-btn">Invite</button>*/
    <>
        <div className="link-generator">
            <GrpInvtLinkGenerator />
        </div>
            
        {isAdmin && (
            <><div><p>You are <strong>ADMIN</strong> of this group.</p></div>
                    
                    <button className="create-board-btn" onClick={() => setShowCreateBoardForm(true)}>Create a Board</button></>
        )}
        
        {error && <div className="board-list-error">{error}</div>}

        {showCreateBoardForm && (
            <div className="create-board-overlay" onClick={() => setShowCreateBoardForm(false)}>
                <div className="create-board-form-content" onClick={(e) => e.stopPropagation()}>
                    <button className="close-btn" onClick={() => setShowCreateBoardForm(false)}>X</button>
                    <CreateBoardForm onSuccess={handleBoardCreated} />
                </div>
            </div>
        )}

        <p>Click to a Kanban board of your choice to open.</p>
        <div className="board-table-container">
            <GroupBoardTable key={refreshKey} />
        </div>
    </>);
}


export default GroupPage