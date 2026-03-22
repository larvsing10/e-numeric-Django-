from django.shortcuts import render
from django.db.models import Count, Q
from django.db.models.functions import TruncMonth, ExtractHour
from django.views.decorators.cache import cache_page

from .models import Mail, Collaborateur, Echange, Reponse


def accueil(request):
    return render(request, "accueil.html")


#def recherche(request):
#    return render(request, "recherche.html")


#def threads(request):
 #   return render(request, "threads.html")


def graphe(request):
    return render(request, "graphe.html")


@cache_page(60 * 10)
def dashboard(request):

    total_mails = Mail.objects.count()
    total_collaborateurs = Collaborateur.objects.count()
    total_echanges = Echange.objects.count()
    total_threads = Reponse.objects.count()

    # 📈 mails par mois (optimisé)
    mails_par_mois_qs = (
        Mail.objects
        .exclude(date__isnull=True)
        .annotate(mois=TruncMonth("date"))
        .values("mois")
        .annotate(nb=Count("id"))
        .order_by("mois")
    )

    # 👉 conversion pour JS (IMPORTANT)
    labels = [row["mois"].strftime("%Y-%m") for row in mails_par_mois_qs]
    data = [row["nb"] for row in mails_par_mois_qs]

    # top envoyeurs
    top_envoyeurs = (
        Echange.objects
        .values("envoyeur__email")
        .annotate(nb=Count("id"))
        .order_by("-nb")[:10]
    )

    # top recepteurs
    top_recepteurs = (
        Echange.objects
        .values("recepteur__email")
        .annotate(nb=Count("id"))
        .order_by("-nb")[:10]
    )

    # horaires atypiques (on garde car tu l'as choisi)
    mails_horaires_atypiques = (
        Mail.objects
        .exclude(date__isnull=True)
        .annotate(heure=ExtractHour("date"))
        .filter(Q(heure__lte=6) | Q(heure__gte=22))
        .count()
    )

    # interne vs externe
    echanges_internes = (
        Echange.objects
        .filter(
            envoyeur__email__iendswith="@enron.com",
            recepteur__email__iendswith="@enron.com",
        )
        .count()
    )

    echanges_externes = (
        Echange.objects
        .exclude(
            envoyeur__email__iendswith="@enron.com",
            recepteur__email__iendswith="@enron.com",
        )
        .count()
    )

    context = {
        "total_mails": total_mails,
        "total_collaborateurs": total_collaborateurs,
        "total_echanges": total_echanges,
        "total_threads": total_threads,
        "labels": labels,
        "data": data,
        "top_envoyeurs": top_envoyeurs,
        "top_recepteurs": top_recepteurs,
        "mails_horaires_atypiques": mails_horaires_atypiques,
        "echanges_internes": echanges_internes,
        "echanges_externes": echanges_externes,
    }

    return render(request, "dashboard.html", context)





from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from django.contrib.postgres.search import SearchQuery, SearchRank

from .models import Mail, Echange, Copie


def recherche(request):

    query = request.GET.get("q", "").strip()
    date_debut = request.GET.get("date_debut")
    date_fin = request.GET.get("date_fin")
    expediteur = request.GET.get("expediteur", "").strip()

    mails = Mail.objects.all()

    # 🔎 MOT CLE (optionnel)
    if query:
        search_query = SearchQuery(query)
        mails = mails.annotate(
            rank=SearchRank("search_vector", search_query)
        ).filter(rank__gte=0.05).order_by("-rank")

    # 📅 DATE (optionnel)
    if date_debut:
        mails = mails.filter(date__gte=date_debut)

    if date_fin:
        mails = mails.filter(date__lte=date_fin)

    # 👤 EXPEDITEUR (optionnel)
    if expediteur:
        mails = mails.filter(
            echanges__envoyeur__email__icontains=expediteur
        )

    # 🔥 si aucun filtre → ne pas charger 800k mails
    if not (query or date_debut or date_fin or expediteur):
        mails = Mail.objects.none()

    # ⚠️ OPTIMISATION
    mails = mails.only("id", "objet", "date")[:50]

    return render(request, "recherche.html", {
        "mails": mails
    })


# 📄 PAGE DETAIL
def mail_detail(request, mail_id):

    mail = get_object_or_404(Mail, pk=mail_id)

    echanges = (
        Echange.objects
        .filter(mail=mail)
        .select_related("envoyeur", "recepteur")
    )

    copies = (
        Copie.objects
        .filter(email=mail)
        .select_related("cc", "bcc")
    )

    context = {
        "mail": mail,
        "echanges": echanges,
        "copies": copies,
    }

    return render(request, "mail_detail.html", context)





from django.shortcuts import render, get_object_or_404
from .models import Mail, Reponse, Echange


def threads(request):

    query = """
    SELECT DISTINCT r.id_reponse
    FROM reponse r
    WHERE r.id_reponse IS NOT NULL
    AND r.id_reponse <> ''
    ORDER BY r.id_reponse
    LIMIT 1000;
    """

    with connection.cursor() as cursor:
        cursor.execute(query)
        rows = cursor.fetchall()

    roots = [row[0] for row in rows if row[0]]

# 🔥 juste ça en plus
    threads = []
    for r in roots:
        try:
            threads.append(Mail.objects.get(id=r))
        except:
            pass

    return render(request, "threads.html", {
        "threads": threads
})




def get_thread(mail_id):

    thread = []

    def dfs(current_id):
        mail = Mail.objects.get(id=current_id)
        thread.append(mail)

        # récupérer réponses
        reponses = Reponse.objects.filter(reponse_id=current_id)

        for r in reponses:
            dfs(r.id_mail)

    dfs(mail_id)

    # tri par date
    thread.sort(key=lambda x: x.date or 0)

    return thread




from django.db import connection
from django.shortcuts import render


from django.db import connection
from django.shortcuts import render, get_object_or_404

from .models import Echange


def thread_detail(request, mail_id):

    # 🔥 REQUETE SQL RECURSIVE (graphe complet)
    query = """
    WITH RECURSIVE thread AS (

        SELECT id
        FROM mail
        WHERE id = %s

        UNION

        SELECT 
            CASE 
                WHEN r.id_mail = t.id THEN r.id_reponse
                ELSE r.id_mail
            END
        FROM reponse r
        JOIN thread t 
            ON r.id_mail = t.id OR r.id_reponse = t.id
    )

    SELECT m.id, m.objet, m.date, m.contenu
    FROM mail m
    JOIN thread t ON m.id = t.id
    ORDER BY m.date ASC;
    """

    # 🔥 EXECUTION SQL
    with connection.cursor() as cursor:
        cursor.execute(query, [mail_id])
        columns = [col[0] for col in cursor.description]
        rows = cursor.fetchall()

    # 🔥 TRANSFORMATION EN DICT
    messages = [dict(zip(columns, row)) for row in rows]

    # 🔥 TRI SECURITE (évite bugs date)
    messages.sort(key=lambda x: x["date"] or 0)

    # 🔥 RECUPERATION DES ECHANGES (From / To)
    echanges = {
        m["id"]: list(
            Echange.objects
            .filter(mail_id=m["id"])
            .select_related("envoyeur", "recepteur")
        )
        for m in messages
    }

    return render(request, "thread_detail.html", {
        "messages": messages,
        "echanges": echanges
    })