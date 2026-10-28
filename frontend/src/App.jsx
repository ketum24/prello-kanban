import { use, useState } from 'react'
import reactLogo from './assets/react.svg'
import viteLogo from './assets/vite.svg'
import heroImg from './assets/hero.png'
import './App.css'
import Home from './pages/Home'
import DashBoard from './pages/DashBoard'
import GroupDetail from './pages/GroupDetail'
import {createBrowserRouter, RouterProvider} from 'react-router-dom'
import Board from './pages/Board'

function App() {

  const router = createBrowserRouter([
    { path: "/", element: <Home /> },
    { path: "/dashboard", element: <DashBoard />  },
    { path: "/groups/:group_id", element: <GroupDetail /> },
    { path: "/boards/:board_id", element: <Board /> },
    { path: "/boards/", element: <Board /> }, // local test ( prototyping ) route
    
 
  ]);

  return (
    <RouterProvider router={router}/>
  )
}



export default App
