import type { ReactNode } from "react";
import SignedInLayout from "@/app/(app)/layout";
import Chat from "@/app/(app)/page";
import Courses from "@/app/(app)/courses/page";
import Dev from "@/app/(app)/dev/page";
import Profile from "@/app/(app)/profile/page";
import Schedule from "@/app/(app)/schedule/page";
import Scrum from "@/app/(app)/scrum/page";
import Backlog from "@/app/backlog/page";
import Login from "@/app/login/page";
import NotFound from "@/app/not-found";
import Policy from "@/app/course-review-policy/page";
import Signup from "@/app/signup/page";
import Welcome from "@/app/welcome/page";
import { usePathname } from "./navigation";

const signedIn = (page: ReactNode) => <SignedInLayout>{page}</SignedInLayout>;

const ROUTES: Record<string, ReactNode> = {
  "/": signedIn(<Chat />),
  "/courses": signedIn(<Courses />),
  "/dev": signedIn(<Dev />),
  "/profile": signedIn(<Profile />),
  "/schedule": signedIn(<Schedule />),
  "/scrum": signedIn(<Scrum />),
  "/backlog": <Backlog />,
  "/course-review-policy": <Policy />,
  "/login": <Login />,
  "/signup": <Signup />,
  "/welcome": <Welcome />,
};

/** The real route files, resolved the way Next.js does, so redirects and guards are tested end to end. */
export default function App() {
  return ROUTES[usePathname()] ?? <NotFound />;
}
