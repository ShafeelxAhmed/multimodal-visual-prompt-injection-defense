import PageLayout from "../components/layout/PageLayout";
import AboutHero from "../components/about/AboutHero";
import AboutToc from "../components/about/AboutToc";
import AboutProblem from "../components/about/AboutProblem";
import AboutMethodology from "../components/about/AboutMethodology";
import AboutResults from "../components/about/AboutResults";
import AboutRoadmap from "../components/about/AboutRoadmap";
import AboutPlayground from "../components/about/AboutPlayground";

export default function About() {
  return (
    <PageLayout>
      <AboutHero />
      <AboutToc />
      <AboutProblem />
      <AboutMethodology />
      <AboutResults />
      <AboutRoadmap />
      <AboutPlayground />
    </PageLayout>
  );
}