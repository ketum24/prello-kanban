import { useEffect, useState, } from "react";
import { useParams, useNavigate } from 'react-router-dom';
import Card from "../ui/Card";
import Button from "../ui/Button";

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
        return <div className="text-sm text-gray-500">Loading boards...</div>;
    }
        
    if (error) {
        return <div className="text-sm text-red-600">{error}</div>;
    }

    return(
        <div>
            <div className="flex items-center justify-between">
                <h2 className="text-lg font-semibold text-gray-900">Boards</h2>
                <span className="text-sm text-gray-500">{boards.length} total</span>
            </div>

            {boards.length === 0 ? (
                <div className="mt-4 rounded-xl border border-dashed border-gray-300 p-8 text-center text-sm text-gray-500">
                    No boards found.
                </div>
            ) : (
                <div className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                    {boards.map((board) => (
                        <Card key={board.id} className="flex flex-col justify-between p-5">
                            <div>
                                <p className="text-xs font-medium uppercase tracking-wide text-gray-400">Board</p>
                                <h3 className="mt-1 text-base font-semibold text-gray-900">{board.title}</h3>
                            </div>
                            <Button
                                variant="secondary"
                                className="mt-5 w-full"
                                onClick={() => navigate(`/groups/${group_id}/boards/` + board.id)}
                            >
                                View board
                            </Button>
                        </Card>
                    ))}
                </div>
            )}
        </div>
    );
}

export default GroupBoardTable;
