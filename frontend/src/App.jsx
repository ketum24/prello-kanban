import './App.css'
import Home from './pages/Home'
import DashBoard from './pages/DashBoard'
import GroupPage from './pages/GroupPage'
import InvitePage from './pages/InvitePage'
import NotFoundPage from './pages/NotFoundPage'
import {createBrowserRouter, RouterProvider} from 'react-router-dom'
import Board from './pages/Board'

function App() {

  const router = createBrowserRouter([
    { path: "/", element: <Home /> },
    { path: "/dashboard", element: <DashBoard />  },
    { path: "/groups/:group_id", element: <GroupPage /> },
    { path: "/groups/:group_id/boards/:board_id", element: <Board /> },
    { path: "/invite/:code", element: <InvitePage /> },
    { path: "*", element: <NotFoundPage /> },
    //{ path: "/boards/", element: <Board /> }, // local test ( prototyping ) route
    
 
  ]);

  return (
    <RouterProvider router={router}/>
  )
}



export default App
