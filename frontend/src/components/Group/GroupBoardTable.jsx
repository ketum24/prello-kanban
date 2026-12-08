import { useEffect, useState, } from "react";
import { useParams, useNavigate } from 'react-router-dom';

function GroupBoardTable() {
    const [boards, setBoards] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const navigate = useNavigate();
    const { group_id } = useParams();
    
    useEffect (() => {
        /* FETCH BOARDS*/
        const fetchGroupBoards = async () => {
            try {
                const token = localStorage.getItem('accessToken');
                const response2 = await fetch(`${import.meta.env.VITE_API_URL}/groups/${group_id}/boards`, {
                    method: 'GET',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                });
                if (response2.ok) {
                    const data = await response2.json();
                    setBoards(data);
                } else {
                        setError("Failed to fetch boards.");
                }
            } catch (err) {
                console.error("Error fetching boards:", err);
                setError("Network error fetching boards.");
            } finally {
                setLoading(false);
            }
        };

        fetchGroupBoards();
    }, [group_id]);
        
    if (loading) {
        return <div className="board-list-loading">Loading boards...</div>;
    }
        
    if (error) {
        return <div className="board-list-error">{error}</div>;
    }

    return(
        <div className="board-list-container">
            <h2>Boards</h2>
            {boards.length === 0 ? (
                <p>No boards found.</p>
            ) : (
                <table className="board-list-table">
                    <thead>
                        <tr>
                            <th>#</th>
                            <th>Board Title</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        {boards.map((board) => (
                            <tr key={board.id}>
                                <td>{board.id}</td>
                                <td><strong>{board.title}</strong></td>
                                <td>
                                    <button className="view-board-btn" onClick={() => navigate(`/groups/${group_id}/boards/` + board.id)}>
                                        View
                                    </button>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            )}
        </div>
    )
        
}

export default GroupBoardTable