import PageLayout from "../components/layout/PageLayout";
import Hero from "../components/home/Hero";
import Threat from "../components/home/Threat";
import Pipeline from "../components/home/Pipeline";
import ReportShowcase from "../components/home/ReportShowcase";
import WhyDeepSight from "../components/home/WhyDeepSight";

export default function Home() {
  return (
    <PageLayout>
      <Hero />
      <Threat />
      <Pipeline />
      <ReportShowcase />
      <WhyDeepSight />
    </PageLayout>
  );
}