import datetime
from random import shuffle
import random
from django.shortcuts import redirect, render
import website
from website.models import *
from django.http import Http404, HttpResponse
from django.core import serializers

from .forms import AdmissionForm

# === ADDED IMPORT ===
from administration.models import MeetingMinutes 
# ====================

def home_page(request):
    """
    This function is used to render the home page of the website.
    :param request: The request that is sent to the server.
    :return: The rendered html file of the home page.
    """
    if request.method == "GET":
        anouncement = HomeAnouncement.objects.all().first()
        testimonials = Testimonials.objects.all()
        updates = HomeUpdates.objects.all()
        events = HomeEvents.objects.all().order_by("?")
        gallery_imgs = Gallery.objects.all().order_by("?")[:20]
        upcomingEvents = UpcomingEvents.objects.all().order_by("-date")[:15]
        recruiters = Recruiters.objects.all()
        recruiters3 = recruiters.order_by("?")
        recruiters2 = recruiters.order_by("?")
        achivements = Achivements.objects.order_by("?")
        image_urls = gallery_imgs[:6]
        gallery_data = Gallery.objects.all().order_by("?")[:20]
        context = {
            "anouncement": anouncement,
            "Testimonials": testimonials,
            "updates": updates,
            "Events": events,
            "gallery": gallery_imgs,
            "imgs": image_urls,
            "gallery_data": gallery_data,
            "upcomingEvents": upcomingEvents,
            "recruiters": recruiters,
            "recruiters2": recruiters2,
            "recruiters3": recruiters3,
            "achivements": achivements,
        }
        return render(request, "home.html", context=context)


def events_page(request):
    events = UpcomingEvents.objects.all()[::-1]
    hero_img = Hero_Image.objects.all().filter(page="events").first()
    hero_title = "Events"
    gallery_imgs = Gallery.objects.all().order_by("?")[:6]
    context = {
        "events": events,
        "hero_img": hero_img,
        "hero_title": hero_title,
        "gallery": gallery_imgs,
    }

    return render(request, "Events.html", context=context)


CEAT_OVERVIEWS = (
    {
        "label": "CEAT Overview (English)",
        "lang": "EN",
        "pdf_path": "pdfs/ceat/CEAT_Overview_English.pdf",
    },
    {
        "label": "CEAT Overview (Malayalam)",
        "lang": "ML",
        "pdf_path": "pdfs/ceat/CEAT_Overview_Malayalam.pdf",
    },
)

CEAT_BRANCHES = (
    {"code": "CE", "name": "Civil Engineering"},
    {"code": "CSE", "name": "Computer Science & Engineering"},
    {
        "code": "AIML",
        "name": "Computer Science & Engineering (Artificial Intelligence and Machine Learning)",
        "model_subtitle": "CEAT Model Question Paper (Domain Sections)",
    },
    {"code": "CSBS", "name": "Computer Science & Business Systems"},
    {
        "code": "CYBER",
        "name": "Computer Science & Engineering (Cyber Security)",
        "model_subtitle": "CEAT Model Question Paper (Domain Sections)",
    },
    {"code": "CSDS", "name": "Computer Science & Engineering (Data Science)"},
    {"code": "ECE", "name": "Electronics & Communication Engineering"},
    {
        "code": "VLSI",
        "name": "Electronics Engineering (VLSI Design and Technology)",
    },
    {"code": "EEE", "name": "Electrical & Electronics Engineering"},
    {"code": "ME", "name": "Mechanical Engineering"},
)

CEAT_EXTRA_MODEL_PAPERS = (
    {
        "code": "PART D",
        "name": "Professional Readiness (Common to All Branches)",
        "subtitle": "CEAT Model Question Paper · Decision-Making MCQ Test (20 Questions · 10 Minutes)",
        "pdf_path": "pdfs/ceat/Part_D_CEAT_Model_Question_Paper_2027.pdf",
        "full_width": True,
    },
)

CEAT_TAB_SPECS = (
    {
        "id": "model-paper",
        "label": "Model Question Papers",
        "icon": "description",
        "suffix": "Model_Question_Paper_2027",
        "doc_label": "CEAT Model Question Paper",
        "description": "Branch-wise CEAT sample question papers and Part D (Professional Readiness) to practice exam format, question patterns, and timing.",
        "extra_items": CEAT_EXTRA_MODEL_PAPERS,
    },
    {
        "id": "syllabus",
        "label": "Syllabus",
        "icon": "menu_book",
        "suffix": "Syllabus_2027",
        "doc_label": "CEAT Syllabus",
        "description": "Detailed branch-wise CEAT entrance syllabus covering core subjects, domain concepts, reasoning, and English.",
        "extra_items": (),
    },
)


def _build_ceat_tabs():
    """Build tab definitions and branch PDF paths for the admission page."""
    return [
        {
            **{k: v for k, v in spec.items() if k != "extra_items"},
            "items": [
                *[
                    {
                        "code": branch["code"],
                        "name": branch["name"],
                        "subtitle": (
                            branch.get("model_subtitle", spec["doc_label"])
                            if spec["id"] == "model-paper"
                            else spec["doc_label"]
                        ),
                        "pdf_path": f"pdfs/ceat/{branch['code']}_CEAT_{spec['suffix']}.pdf",
                        "full_width": False,
                    }
                    for branch in CEAT_BRANCHES
                ],
                *[
                    {
                        "full_width": False,
                        **extra,
                    }
                    for extra in spec["extra_items"]
                ],
            ],
        }
        for spec in CEAT_TAB_SPECS
    ]


def admission_page(request):
    hero_img = Hero_Image.objects.all().filter(page="admissions").first()
    hero_title = "Admission"
    return render(
        request,
        "admission.html",
        context={
            "hero_img": hero_img,
            "hero_title": hero_title,
            "ceat_overviews": CEAT_OVERVIEWS,
            "ceat_tabs": _build_ceat_tabs(),
        },
    )


def admission_stat_page(request):
    hero_img = Hero_Image.objects.all().filter(page="admissions").first()
    hero_title = "Admission Statistics"
    years = [
        year[0] for year in AdmissionStatistics.objects.values_list("year").distinct()
    ]
    context_temp = {"hero_img": hero_img, "hero_title": hero_title, "years": years}
    if request.method == "GET":
        yr = request.GET.get("year")
        if yr:
            table = AdmissionStatistics.objects.all().filter(year=yr)
            graph = AdmissionGraph.objects.all().filter(year=yr)
            context = {**context_temp, "table": table, "graph": graph, "year": yr}
        else:
            table = AdmissionStatistics.objects.all().filter(year=years[0])
            graph = AdmissionGraph.objects.all().filter(year=years[0])
            context = {**context_temp, "table": table, "graph": graph, "year": years[0]}
        return render(request, "admission_stats.html", context=context)
    else:
        return Http404("Page Not Found")


def nirf_page(request):
    pdfs = NirfPDFs.objects.all().order_by("-year")
    return render(request, "nirf.html", context={"pdfs":pdfs})


def nba_page(request):
    # Fetch all compliance links and group them by department label
    all_links = NBAComplianceLink.objects.all()
    # Build an ordered dict: {dept_label: [link, ...]}
    from collections import OrderedDict
    dept_links = OrderedDict()
    for link in all_links:
        label = link.get_department_display()
        if label not in dept_links:
            dept_links[label] = []
        dept_links[label].append(link)

    return render(request, "nba.html", context={"dept_links": dept_links})


def gallery_page(request):
    if request.method == "GET":
        if request.GET.get("dep"):
            department = request.GET.get("dep")
            if department == "ALL":
                gallery_imgs = Gallery.objects.all().order_by("?")
                if gallery_imgs:
                    context = {"gallery": gallery_imgs, "dep": department}
                    return render(request, "gallery.html", context=context)
            else:
                gallery_imgs = Gallery.objects.filter(department=department)
                if gallery_imgs:
                    context = {"gallery": gallery_imgs, "dep": department}
                    return render(request, "gallery.html", context=context)
        else:
            gallery_imgs = Gallery.objects.all().order_by("?")
            if gallery_imgs:
                context = {"gallery": gallery_imgs}
                return render(request, "gallery.html", context=context)
            else:
                return render(request, "gallery.html", {"error": "No images found"})
    return render(
        request, "gallery.html", {"error": "No images found", "dep": department}
    )


def alumini_page(request):
    return render(request, "Alumini.html")


def facilities_page(request):
    """Displays the facilities page"""
    facilities = Facilities.objects.all()
    hero_img = Hero_Image.objects.all().filter(page="facilities").first()
    hero_title = "Facilities"
    context = {"facilities": facilities, "hero_img": hero_img, "hero_title": hero_title}
    return render(request, "facilities.html", context)


def research_page(request, slug):
    hero_img = Hero_Image.objects.all().filter(page="research").first()
    updates = HomeUpdates.objects.all()
    context_temp = {"hero_img": hero_img, "slug": slug, "updates": updates}

    match slug:
        case "index":
            hero_title = "Research"
            
            # === ADDED LOGIC ===
            minutes = MeetingMinutes.objects.filter(category="rnd").order_by('-date')
            context = {"hero_title": hero_title, "minutes": minutes, **context_temp}
            # ===================

            return render(request, "researchAndConsultancy/index.html", context)
        case "consultancy":
            context = {
                "hero_title": "Academic Consultancy",
                "academic_consultancy": AcademicConsultancy.objects.all(),
                **context_temp,
            }
            return render(
                request, "researchAndConsultancy/academic_consultancy.html", context
            )
        case "parternship":
            context = {
                "hero_title": "Academic Partnership",
                "academic_partnership": AcademicPartnerShip.objects.all(),
                **context_temp,
            }
            return render(
                request, "researchAndConsultancy/academic_partnership.html", context
            )
        case "conference":
            context = {
                **context_temp,
                "hero_title": "Conference & Symposium ",
                "conferences": Conference.objects.all(),
            }
            return render(request, "researchAndConsultancy/conference.html", context)
        case "funded_projects":
            hero_title = "Funded Projects"

            cse_projects = FundedProjects.objects.all().filter(department="CSE")
            ece_projects = FundedProjects.objects.all().filter(department="ECE")
            eee_projects = FundedProjects.objects.all().filter(department="EEE")
            me_projects = FundedProjects.objects.all().filter(department="ME")
            ce_projects = FundedProjects.objects.all().filter(department="CE")
            bsh_projects = FundedProjects.objects.all().filter(department="BSH")
            context = {
                "cse_projects": cse_projects,
                "ece_projects": ece_projects,
                "eee_projects": eee_projects,
                "me_projects": me_projects,
                "ce_projects": ce_projects,
                "bsh_projects": bsh_projects,
                "hero_title": hero_title,
                **context_temp,
            }
            return render(
                request, "researchAndConsultancy/funded_projects.html", context
            )
        case "publications":
            publications = FacultyStudentPublications.objects.all()
            context = {
                **context_temp,
                "hero_title": "Publications",
                "publications": publications,
            }
            return render(request, "researchAndConsultancy/publications.html", context)
        case "phd":
            context = {
                **context_temp,
                "hero_title": "Faculty pursing PHD",
                "phd": PHD_Faculty.objects.all(),
            }

            return render(
                request, "researchAndConsultancy/phd_faculty.html", context
            )
        case "scholars":
            context = {
                **context_temp,
                "hero_title": "Research Scholars",
                "phd": ResearchScholar.objects.all(),
            }

            return render(
                request, "researchAndConsultancy/research_scholars.html", context
            )
        case "awarded":
            context = {
                **context_temp,
                "hero_title": "Faculty with PHD",
                "phd": AwardedPHD.objects.all(),
            }

            return render(
                request, "researchAndConsultancy/awarded_phd.html", context
            )
        case "research_guides":
            research_guides = ResearchGuides.objects.all()
            context = {
                **context_temp,
                "hero_title": "KTU Approved RESEARCH GUIDES",
                "research_guides": research_guides,
            }

            return render(
                request, "researchAndConsultancy/research_guides.html", context
            )
        case "patents":
            from itertools import groupby
            patents_qs = Patent.objects.all().order_by("-academic_year", "-date_of_publishing")
            grouped = []
            for year, items in groupby(patents_qs, key=lambda p: p.academic_year):
                grouped.append((year, list(items)))
            context = {
                **context_temp,
                "hero_title": "Patents Published",
                "grouped_patents": grouped,
                "patents": patents_qs,
            }
            return render(request, "researchAndConsultancy/patents.html", context)
        case other:
            raise Http404("Page Kanumanilla")


def library(request, slug):
    hero_img = Hero_Image.objects.all().filter(page="library").first()
    context_temp = {"hero_img": hero_img, "slug": slug}
    match slug:
        case "nptel":
            hero_title = "NPTEL"
            pdfs = Nptel.objects.all()
            context = {"hero_title": hero_title, "pdfs": pdfs, **context_temp}
            return render(request, "library/nptel.html", context)
        case "e-resources":
            context = {
                "hero_title": "E-Resources",
                **context_temp,
            }
            return render(
                request, "researchAndConsultancy/academic_consultancy.html", context
            )


def test_page(request):
    return render(request, "Test.html")


def server_error_page(request):
    return render(request, "Errors/500.html", status=500)


def not_found_error_page(request, exception):
    return render(request, "Errors/404.html", status=404)


def websiteteam(request):
    return render(
        request,
        "webteam.html",
        context={
            "data": WebsiteTeam.objects.all(),
            "hero_title": "Website Team",
            "hero_img": Hero_Image.objects.filter(page="webteam").first(),
        },
    )


def quality_policy(request):
    return render(
        request,
        "QualityPolicy.html",
        context={
            "data": QualityPolicy.objects.first(),
            "hero_title": "Quality Policy",
            "hero_img": Hero_Image.objects.filter(page="quality_policy").first(),
        },
    )


def admission_form(request):
    if request.method == 'POST':
        form = AdmissionForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('success')  # Redirect to a success page
    else:
        form = AdmissionForm()
    return render(request, 'admission_form.html', {'form': form})